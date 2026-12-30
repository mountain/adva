use adva_issuer_deferred_genesis_intake_candidate::{
    IntakeErrorV0, parse_issuer_deferred_genesis_v0,
};

pub const EXTERNAL_BRIDGE_SCHEMA_V0: &str = "adva.research.external-genesis-bridge.v0";
pub const EXTERNAL_BRIDGE_SCOPE_V0: &str = "ExternalBridgeOnly";

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ExternalBridgeRequestV0<'a> {
    pub payload_json: &'a [u8],
    pub externally_bound_payload_digest: &'a str,
    pub native_registration_requested: bool,
}

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ExternalBridgeReceiptV0 {
    pub schema: &'static str,
    pub candidate_status: &'static str,
    pub witness_schema: &'static str,
    pub witness_version: u32,
    pub authority_scope: &'static str,
    pub native_registration_allowed: bool,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ExternalBridgeErrorV0 {
    NativeRegistrationForbidden,
    Candidate(IntakeErrorV0),
}

pub fn inspect_external_genesis_v0(
    request: ExternalBridgeRequestV0<'_>,
) -> Result<ExternalBridgeReceiptV0, ExternalBridgeErrorV0> {
    if request.native_registration_requested {
        return Err(ExternalBridgeErrorV0::NativeRegistrationForbidden);
    }
    let parsed = parse_issuer_deferred_genesis_v0(
        request.payload_json,
        request.externally_bound_payload_digest,
    )
    .map_err(ExternalBridgeErrorV0::Candidate)?;
    Ok(ExternalBridgeReceiptV0 {
        schema: EXTERNAL_BRIDGE_SCHEMA_V0,
        candidate_status: parsed.status,
        witness_schema: adva_witness::WITNESS_SCHEMA_V0,
        witness_version: adva_witness::WITNESS_VERSION_V0,
        authority_scope: EXTERNAL_BRIDGE_SCOPE_V0,
        native_registration_allowed: false,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use adva_issuer_deferred_genesis_intake_candidate::{
        GENESIS_PAYLOAD_SCHEMA_V0, ISSUER_DEFERRED_STATUS_V0,
    };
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

    fn inspect(
        value: &Value,
        digest: &str,
        register: bool,
    ) -> Result<ExternalBridgeReceiptV0, ExternalBridgeErrorV0> {
        inspect_external_genesis_v0(ExternalBridgeRequestV0 {
            payload_json: &serde_json::to_vec(value).unwrap(),
            externally_bound_payload_digest: digest,
            native_registration_requested: register,
        })
    }

    #[test]
    fn real_payload_returns_external_receipt() {
        let receipt = inspect(&payload(), DIGEST, false).unwrap();
        assert_eq!(receipt.candidate_status, ISSUER_DEFERRED_STATUS_V0);
        assert_eq!(receipt.authority_scope, "ExternalBridgeOnly");
        assert!(!receipt.native_registration_allowed);
    }

    #[test]
    fn fresh_payload_reuses_external_boundary() {
        let mut value = payload();
        value["parent_target_digest"] = json!("fixture:fresh-parent:v0");
        value["successor_ordinal"] = json!(2);
        value["owner"]["id"] = json!("fixture.fresh-owner");
        let receipt = inspect(&value, &"a".repeat(64), false).unwrap();
        assert_eq!(receipt.candidate_status, ISSUER_DEFERRED_STATUS_V0);
        assert_eq!(receipt.authority_scope, EXTERNAL_BRIDGE_SCOPE_V0);
    }

    #[test]
    fn native_registration_request_is_refused_before_parse() {
        let malformed = json!({"schema": "wrong"});
        assert_eq!(
            inspect(&malformed, "bad", true),
            Err(ExternalBridgeErrorV0::NativeRegistrationForbidden)
        );
    }

    #[test]
    fn malformed_digest_retains_candidate_refusal() {
        assert_eq!(
            inspect(&payload(), "bad", false),
            Err(ExternalBridgeErrorV0::Candidate(
                IntakeErrorV0::SuccessorPayloadDigest
            ))
        );
    }

    #[test]
    fn wrong_schema_retains_candidate_refusal() {
        let mut value = payload();
        value["schema"] = json!("wrong");
        assert_eq!(
            inspect(&value, DIGEST, false),
            Err(ExternalBridgeErrorV0::Candidate(IntakeErrorV0::Schema))
        );
    }

    #[test]
    fn receipt_binds_witness_surface_without_granting_authority() {
        let receipt = inspect(&payload(), DIGEST, false).unwrap();
        assert_eq!(receipt.witness_schema, adva_witness::WITNESS_SCHEMA_V0);
        assert_eq!(receipt.witness_version, adva_witness::WITNESS_VERSION_V0);
        assert_ne!(receipt.authority_scope, "NativeAuthority");
    }

    #[test]
    fn receipt_field_values_are_exact() {
        let receipt = inspect(&payload(), DIGEST, false).unwrap();
        assert_eq!(receipt.schema, "adva.research.external-genesis-bridge.v0");
        assert_eq!(receipt, receipt.clone());
    }

    #[test]
    fn repeated_external_inspection_is_deterministic() {
        let first = inspect(&payload(), DIGEST, false).unwrap();
        let second = inspect(&payload(), DIGEST, false).unwrap();
        assert_eq!(first, second);
    }
}
