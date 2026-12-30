use serde::Deserialize;

pub const GENESIS_PAYLOAD_SCHEMA_V0: &str =
    "adva.research.genesis-stamped-target-successor.payload.v0";
pub const ISSUER_DEFERRED_STATUS_V0: &str = "ParsedGenesis/IndependentIssuerRequired";

#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct OwnerV0 {
    pub id: String,
    pub version: u64,
}

#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct GenesisPayloadV0 {
    pub schema: String,
    pub parent_target_digest: String,
    pub successor_ordinal: u64,
    pub owner: OwnerV0,
    pub authority_origin_envelope_digest: String,
    pub constitutive_rule: String,
    pub nonretroactivity_guard: bool,
    pub creation_mode: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct IssuerDeferredGenesisIntakeV0 {
    pub parent_target_digest: String,
    pub successor_payload_digest: String,
    pub successor_ordinal: u64,
    pub owner: OwnerV0,
    pub authority_origin_envelope_digest: String,
    pub status: &'static str,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IntakeErrorV0 {
    Decode,
    Schema,
    ParentTargetDigest,
    SuccessorPayloadDigest,
    SuccessorOrdinal,
    OwnerId,
    OwnerVersion,
    AuthorityOriginEnvelope,
    ConstitutiveRule,
    NonretroactivityGuard,
    CreationMode,
}

pub fn parse_issuer_deferred_genesis_v0(
    bytes: &[u8],
    externally_bound_payload_digest: &str,
) -> Result<IssuerDeferredGenesisIntakeV0, IntakeErrorV0> {
    let payload: GenesisPayloadV0 =
        serde_json::from_slice(bytes).map_err(|_| IntakeErrorV0::Decode)?;

    if payload.schema != GENESIS_PAYLOAD_SCHEMA_V0 {
        return Err(IntakeErrorV0::Schema);
    }
    if payload.parent_target_digest.is_empty() {
        return Err(IntakeErrorV0::ParentTargetDigest);
    }
    if externally_bound_payload_digest.len() != 64
        || !externally_bound_payload_digest
            .bytes()
            .all(|byte| byte.is_ascii_hexdigit())
    {
        return Err(IntakeErrorV0::SuccessorPayloadDigest);
    }
    if payload.successor_ordinal == 0 {
        return Err(IntakeErrorV0::SuccessorOrdinal);
    }
    if payload.owner.id.is_empty() {
        return Err(IntakeErrorV0::OwnerId);
    }
    if payload.owner.version != 0 {
        return Err(IntakeErrorV0::OwnerVersion);
    }
    if payload.authority_origin_envelope_digest.is_empty() {
        return Err(IntakeErrorV0::AuthorityOriginEnvelope);
    }
    if payload.constitutive_rule != "OwnerDeclaredOnlyAtTargetCreation" {
        return Err(IntakeErrorV0::ConstitutiveRule);
    }
    if !payload.nonretroactivity_guard {
        return Err(IntakeErrorV0::NonretroactivityGuard);
    }
    if payload.creation_mode != "ExternalProposedTargetVersion" {
        return Err(IntakeErrorV0::CreationMode);
    }

    Ok(IssuerDeferredGenesisIntakeV0 {
        parent_target_digest: payload.parent_target_digest,
        successor_payload_digest: externally_bound_payload_digest.to_owned(),
        successor_ordinal: payload.successor_ordinal,
        owner: payload.owner,
        authority_origin_envelope_digest: payload.authority_origin_envelope_digest,
        status: ISSUER_DEFERRED_STATUS_V0,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};

    const DIGEST: &str = "0dfab6394036aedce6f9c36712aa0f0df459ee5d1222d552f2a55a1957038815";

    fn payload() -> Value {
        json!({
            "schema": GENESIS_PAYLOAD_SCHEMA_V0,
            "parent_target_digest": "114c136690b27063a8e7b3da111e699b8fe437cac488122079110d9bd54a275c",
            "successor_ordinal": 1,
            "owner": {"id": "adva.a3.higher-constructor-authority", "version": 0},
            "authority_origin_envelope_digest": "predecessor:typed-target-authority-origin-envelope:v0",
            "constitutive_rule": "OwnerDeclaredOnlyAtTargetCreation",
            "nonretroactivity_guard": true,
            "creation_mode": "ExternalProposedTargetVersion"
        })
    }

    fn parse(value: &Value, digest: &str) -> Result<IssuerDeferredGenesisIntakeV0, IntakeErrorV0> {
        parse_issuer_deferred_genesis_v0(&serde_json::to_vec(value).unwrap(), digest)
    }

    #[test]
    fn real_payload_stops_at_issuer_residual() {
        let result = parse(&payload(), DIGEST).unwrap();
        assert_eq!(result.status, ISSUER_DEFERRED_STATUS_V0);
    }

    #[test]
    fn fresh_payload_reuses_the_boundary() {
        let mut value = payload();
        value["parent_target_digest"] = json!("fixture:fresh-parent:v0");
        value["successor_ordinal"] = json!(2);
        value["owner"]["id"] = json!("fixture.fresh-a3-authority");
        let result = parse(&value, &"a".repeat(64)).unwrap();
        assert_eq!(result.successor_ordinal, 2);
        assert_eq!(result.status, ISSUER_DEFERRED_STATUS_V0);
    }

    #[test]
    fn unknown_field_is_refused() {
        let mut value = payload();
        value["registration_requested"] = json!(true);
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::Decode));
    }

    #[test]
    fn missing_field_is_refused() {
        let mut value = payload();
        value.as_object_mut().unwrap().remove("schema");
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::Decode));
    }

    #[test]
    fn wrong_schema_is_refused() {
        let mut value = payload();
        value["schema"] = json!("wrong");
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::Schema));
    }

    #[test]
    fn empty_parent_is_refused() {
        let mut value = payload();
        value["parent_target_digest"] = json!("");
        assert_eq!(
            parse(&value, DIGEST),
            Err(IntakeErrorV0::ParentTargetDigest)
        );
    }

    #[test]
    fn malformed_external_digest_is_refused() {
        assert_eq!(
            parse(&payload(), "not-a-digest"),
            Err(IntakeErrorV0::SuccessorPayloadDigest)
        );
    }

    #[test]
    fn zero_ordinal_is_refused() {
        let mut value = payload();
        value["successor_ordinal"] = json!(0);
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::SuccessorOrdinal));
    }

    #[test]
    fn empty_owner_is_refused() {
        let mut value = payload();
        value["owner"]["id"] = json!("");
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::OwnerId));
    }

    #[test]
    fn owner_version_drift_is_refused() {
        let mut value = payload();
        value["owner"]["version"] = json!(1);
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::OwnerVersion));
    }

    #[test]
    fn empty_origin_is_refused() {
        let mut value = payload();
        value["authority_origin_envelope_digest"] = json!("");
        assert_eq!(
            parse(&value, DIGEST),
            Err(IntakeErrorV0::AuthorityOriginEnvelope)
        );
    }

    #[test]
    fn rule_drift_is_refused() {
        let mut value = payload();
        value["constitutive_rule"] = json!("MutableAfterCreation");
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::ConstitutiveRule));
    }

    #[test]
    fn missing_nonretroactivity_is_refused() {
        let mut value = payload();
        value["nonretroactivity_guard"] = json!(false);
        assert_eq!(
            parse(&value, DIGEST),
            Err(IntakeErrorV0::NonretroactivityGuard)
        );
    }

    #[test]
    fn creation_mode_drift_is_refused() {
        let mut value = payload();
        value["creation_mode"] = json!("NativeTargetVersion");
        assert_eq!(parse(&value, DIGEST), Err(IntakeErrorV0::CreationMode));
    }
}
