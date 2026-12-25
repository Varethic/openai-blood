# Pinned environment credential contracts

All three pinned tests/test_environment_credentials.py definitions actually run native exact direct and task fixtures: create both networking policies and ordinary/strict modes; rotate; existing static bearer and MCP OAuth. One exact synthetic POST, credential/organization/project/beta headers, body and typed auth metadata, secret field absent in response. Native safe trace excludes fake values. Explicit Json serialization remains caller-owned and unchanged.

Credential request, response and auth wrapper Show implementations redact all sensitive/raw metadata, including future auth fields; the fourth native fixture tests even supplied fake unknown value remains present only in explicit JSON. Source Python ambient capture logger/class reflection adapt to native explicit safe trace and Show. No real credential lookup, mutation, SDK fallback or external call.
