# Copyright 2023 Cisco Systems, Inc. and its affiliates

from typing import Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import Annotated

from catalystwan.models.common import (
    SpaceSeparatedIPv4Networks,
    SpaceSeparatedIPv6Networks,
    case_insensitive_literal,
    check_any_of_exclusive_field_sets,
    check_fields_exclusive,
)
from catalystwan.models.policy.policy_definition import (
    PolicyDefinitionBase,
    PolicyDefinitionGetResponse,
    PolicyDefinitionId,
    ReferenceList,
    VariableName,
)

_SequenceIPTypeLiteral = Literal[
    "ipv4",
    "ipv6",
]
SequenceIPType = Annotated[_SequenceIPTypeLiteral, case_insensitive_literal(_SequenceIPTypeLiteral)]


class SecurityGroupIPv4Definition(BaseModel):
    data_prefix: Union[VariableName, SpaceSeparatedIPv4Networks, None] = Field(
        None,
        serialization_alias="dataPrefix",
        validation_alias="dataPrefix",
        description="please keep VariableName as first in Union otherwise json gets malformed during serialization",
    )
    data_prefix_list: Optional[ReferenceList] = Field(
        None, serialization_alias="dataPrefixList", validation_alias="dataPrefixList"
    )
    fqdn: Optional[str] = None
    fqdn_list: Optional[ReferenceList] = Field(None, serialization_alias="fqdnList", validation_alias="fqdnList")
    geo_location: Optional[str] = Field(None, serialization_alias="geoLocation", validation_alias="geoLocation")
    geo_location_list: Optional[ReferenceList] = Field(
        None, serialization_alias="geoLocationList", validation_alias="geoLocationList"
    )
    port: Optional[str] = None
    port_list: Optional[ReferenceList] = Field(None, serialization_alias="portList", validation_alias="portList")
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="after")
    def check_exclusive_fields(self):
        check_any_of_exclusive_field_sets(
            self.__dict__,
            [
                ({"data_prefix", "data_prefix_list"}, False),
                ({"fqdn", "fqdn_list"}, False),
                ({"geo_location", "geo_location_list"}, False),
                ({"port", "port_list"}, False),
            ],
        )
        return self


class SecurityGroupIPv6Definition(BaseModel):
    data_ipv6_prefix: Union[VariableName, SpaceSeparatedIPv6Networks, None] = Field(
        None,
        serialization_alias="dataIPV6Prefix",
        validation_alias="dataIPV6Prefix",
        description="please keep VariableName as first in Union otherwise json gets malformed during serialization",
    )
    data_ipv6_prefix_list: Optional[ReferenceList] = Field(
        None, serialization_alias="dataIPV6PrefixList", validation_alias="dataIPV6PrefixList"
    )
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="after")
    def check_exclusive_fields(self):
        check_fields_exclusive(self.__dict__, {"data_ipv6_prefix", "data_ipv6_prefix_list"}, True)
        return self


class SecurityGroup(PolicyDefinitionBase):
    # TODO: cannot use sequence_ip_type discriminated unions here as this is root of model
    # EndpointAPI would need to support annotated union as payload parameter
    type: Literal["securityGroup"] = "securityGroup"
    mode: Literal["unified"] = "unified"
    sequence_ip_type: SequenceIPType = Field(
        default="ipv4", serialization_alias="sequenceIpType", validation_alias="sequenceIpType"
    )
    definition: Union[SecurityGroupIPv4Definition, SecurityGroupIPv6Definition]

    @model_validator(mode="after")
    def validate_by_sequence_ip_type(self):
        if (self.sequence_ip_type == "ipv6" and not isinstance(self.definition, SecurityGroupIPv6Definition)) or (
            self.sequence_ip_type == "ipv4" and not isinstance(self.definition, SecurityGroupIPv4Definition)
        ):
            raise ValueError(f"Incompatible definition for {self.sequence_ip_type} sequence")
        return self


class SecurityGroupEditPayload(SecurityGroup, PolicyDefinitionId):
    pass


class SecurityGroupGetResponse(SecurityGroup, PolicyDefinitionGetResponse):
    pass
