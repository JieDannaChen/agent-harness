# Component Contracts

<!-- Produced by contract-divider. Reviewed by human before implementation. -->
<!-- Each contract is a complete behavioral specification. Leave nothing for the AI to guess. -->

---

## Contract: [provider-name]-to-[consumer-name]

### Parties

- **Provider:** <!-- which component/module/service produces this interface -->
- **Consumer:** <!-- which component/module/service consumes this interface -->
- **Owner:** <!-- which sub-agent (structure-agent, api-agent, test-agent) implements the provider side -->

### Interface Signature

<!-- The exact programmatic interface. Use the project's language. -->

```
// Example: TypeScript
export interface ExportService {
  toCSV(records: UserRecord[], options?: ExportOptions): ExportResult;
}

export interface ExportOptions {
  delimiter?: string;      // default: ","
  includeHeaders?: boolean; // default: true
  dateFormat?: string;     // default: "ISO-8601"
}

export interface ExportResult {
  content: string;         // the CSV string
  rowCount: number;        // number of data rows (excluding header)
  encoding: "utf-8";
}
```

### Request / Input Schema

<!-- Exact shape of every input. Use JSON Schema notation or language types. -->

| Parameter | Type | Required | Default | Constraints | Description |
|-----------|------|----------|---------|-------------|-------------|
| `records` | `UserRecord[]` | yes | -- | non-empty array; max 10,000 items | The records to export |
| `options` | `ExportOptions` | no | see defaults above | -- | Formatting options |

### Response / Output Schema

<!-- Exact shape of every output, including success AND error cases. -->

**Success (normal path):**

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `content` | `string` | no | CSV-formatted string with header row + data rows |
| `rowCount` | `number` | no | Count of data rows (>= 1 if input was non-empty) |
| `encoding` | `"utf-8"` | no | Always UTF-8 |

**Error cases:**

| Condition | Error Type / Code | Message Pattern | Recovery |
|-----------|------------------|-----------------|----------|
| Empty `records` array | `ValidationError` / 400 | "records must contain at least one item" | Caller retries with non-empty array |
| `records` exceeds 10,000 | `ValidationError` / 400 | "records exceeds maximum of 10000" | Caller pages the request |
| Invalid `dateFormat` | `ValidationError` / 400 | "unsupported dateFormat: {value}" | Caller uses supported format |
| Internal serialization failure | `InternalError` / 500 | "export failed: {reason}" | Caller retries or escalates |

### Behavioral Specification

<!-- Step-by-step description of what happens when this interface is called. -->

1. **Validate inputs:** Check `records` is non-empty and within size limits. Check `options` fields are valid if provided.
2. **Apply defaults:** Merge provided `options` with defaults (`delimiter: ","`, `includeHeaders: true`, `dateFormat: "ISO-8601"`).
3. **Generate header row:** If `includeHeaders` is true, emit column names from `UserRecord` field order: `id, name, email, createdAt`.
4. **Serialize rows:** For each record, format fields using the specified `dateFormat` for date fields. Escape any field containing the delimiter character.
5. **Return result:** Wrap the CSV string in `ExportResult` with accurate `rowCount`.

### State & Side Effects

<!-- What state changes occur? What external systems are affected? -->

- **State changes:** None. This is a pure transformation.
- **Database writes:** None.
- **Events emitted:** None.
- **Cache effects:** None.
- **File system:** None.

<!-- If there ARE side effects, document each one: -->
<!-- - **State changes:** Creates an `ExportJob` record with status `completed`. -->
<!-- - **Events emitted:** Publishes `export.completed` event to message bus. -->

### Invariants

<!-- What must ALWAYS be true about this interface, regardless of input. -->

1. Return value `content` is never null or undefined.
2. If `records` has N items and `includeHeaders` is true, output has exactly N+1 lines.
3. If `records` has N items and `includeHeaders` is false, output has exactly N lines.
4. `rowCount` always equals the number of data rows (not including header).
5. Output encoding is always UTF-8 regardless of input encoding.
6. Fields containing the delimiter are properly escaped (quoted).
7. The method never throws for valid inputs -- all errors are returned as typed error objects.

### Preconditions

<!-- What must be true BEFORE this interface can be called. -->

1. Caller has imported `ExportService` from `src/services/export-service.ts`.
2. `records` array contains fully hydrated `UserRecord` objects (not partial/lazy).
3. If authentication is required, caller has already validated the user's permissions.

### Postconditions

<!-- What is guaranteed to be true AFTER successful return. -->

1. Returned `content` is a valid CSV string parseable by any RFC 4180-compliant parser.
2. `rowCount` matches the actual number of data rows in `content`.
3. No mutation of the input `records` array or its elements.

### Verification

<!-- Exact tests that prove this contract holds. -->

| Test | Type | Description | Key assertion |
|------|------|-------------|---------------|
| `toCSV returns valid CSV for basic records` | unit | Pass 3 UserRecords with default options | Output has 4 lines (1 header + 3 data), rowCount === 3 |
| `toCSV respects includeHeaders: false` | unit | Pass 3 UserRecords with `includeHeaders: false` | Output has 3 lines, no header row |
| `toCSV escapes delimiter in fields` | unit | Pass record with comma in name field | Comma-containing field is double-quoted |
| `toCSV rejects empty records` | unit | Pass empty array | Throws `ValidationError` with expected message |
| `toCSV respects dateFormat` | unit | Pass custom dateFormat | Date fields match specified format |
| `toCSV handles max records` | integration | Pass 10,000 records | Completes within 5s, output is valid |
| `export endpoint returns CSV` | integration | `GET /api/v2/users/export` | Status 200, Content-Type: text/csv, body matches schema |

### Dependencies

<!-- What this contract depends on from other contracts. -->

- **Depends on:** `user-model` contract (provides `UserRecord` type definition)
- **Depended on by:** `export-endpoint` contract (calls this service method)

---

<!-- Copy the full contract section above for each cross-component interface. -->
<!-- Delete all example values and fill in your actual types, methods, and behavior. -->

---

## Contract Summary

| Contract | Provider | Consumer | Interface | Tier-0 Rules Referenced | Status |
|----------|----------|----------|-----------|------------------------|--------|
| <!-- name --> | <!-- module --> | <!-- module --> | <!-- brief --> | <!-- e.g. HSS-CONTRACT-001 --> | not_verified |

---

## End-to-End Flow

<!-- Describe how contracts chain together for the complete user-facing behavior. -->
<!-- This catches integration gaps that individual contracts miss. -->

### Flow: [user-facing scenario name]

```
User action: [what triggers the flow]
    |
    v
[Contract 1: input validation]
    |-- success --> [Contract 2: business logic]
    |-- error ----> [error response to user]
                        |
                        v
                   [Contract 3: persistence / side effects]
                        |
                        v
                   [Contract 4: response formatting]
                        |
                        v
                   User receives: [exact response shape]
```

**Happy path:** Step-by-step narrative of what happens when everything works.

**Error paths:**
1. [Condition] -> [which contract catches it] -> [user sees]
2. [Condition] -> [which contract catches it] -> [user sees]

---

## Review Checklist

- [ ] Every cross-component interface has a contract
- [ ] Every contract has a complete interface signature (not just a name)
- [ ] Every contract has request/response schemas with exact types
- [ ] Every contract lists all error cases with codes and messages
- [ ] Every contract has a behavioral specification (numbered steps)
- [ ] Every contract has invariants (what is always true)
- [ ] Every contract has preconditions and postconditions
- [ ] Every contract has specific verification tests with key assertions
- [ ] Every contract declares its dependencies on other contracts
- [ ] At least one end-to-end flow is documented showing contracts chaining
- [ ] No circular dependencies between contracts
- [ ] State and side effects are explicitly documented (even if "none")
- [ ] Reviewed by: __________________ Date: __________
