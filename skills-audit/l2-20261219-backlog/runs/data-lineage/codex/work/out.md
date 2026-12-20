# Orders lineage: renaming `raw.orders.amount_cents`

**The staging model breaks first.** If the old name disappears, the example `stg_orders` query can no longer resolve `amount_cents`. `fct_revenue` reads the staged amount, not the raw name. Its refresh may be blocked or use stale data. Update the staging expression to read the new name, preserve the output name, type and units, then rebuild both models and reconcile revenue.

These are **example contracts**, not observations of deployed SQL. Assume a PostgreSQL database `shop` at `postgres://warehouse.example.org:5432`, one currency with 100 cents per unit and two materialized models. Replace the identifiers and expressions with those from the compiled models and catalog.

| Job in `orders.prod` | Input dataset | Output dataset | Projection |
| --- | --- | --- | --- |
| `stg_orders` | `shop.raw.orders` | `shop.staging.stg_orders` | `order_id, (amount_cents / 100.0)::numeric(20,2) AS amount` |
| `fct_revenue` | `shop.staging.stg_orders` | `shop.mart.fct_revenue` | `SUM(amount) AS revenue` |

## Capture and event schema

Have the model runner send OpenLineage `RunEvent` JSON to Marquez with `POST /api/v1/lineage` and `Content-Type: application/json`. Each model attempt gets a fresh UUID. Send `START` with known inputs, then exactly one `COMPLETE`, `FAIL` or `ABORT` with the same `run.runId` and job identity. Keep attempted inputs on failure. Publish the full input and output snapshot on success, even if the schema did not change.

Parse each model's compiled SQL in the warehouse dialect against the catalog. Resolve aliases and expand stars. For each output field, record its immediate input triples `(namespace, name, field)` in `outputs[].facets.columnLineage.fields[outputField].inputFields`. Match each triple to an input schema and the output keys to the output schema. Put row-wide dependencies such as filters in `columnLineage.dataset`. Reparse on model or schema changes; flag unresolved references as incomplete coverage in CI.

The following JSON Schema (Draft 2020-12, written in YAML) extends the official event and facet definitions. `eventTime` is the event timestamp, `producer` identifies the emitter version, and `schemaURL` identifies the event definition. Each facet has its own `_producer` and `_schemaURL`.

```yaml
$schema: https://json-schema.org/draft/2020-12/schema
$ref: https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent
required: [eventType]
properties:
  eventType: { enum: [START, COMPLETE, FAIL, ABORT] }
if:
  properties:
    eventType: { const: COMPLETE }
then:
  required: [inputs, outputs]
  properties:
    inputs:
      minItems: 1
      items: { $ref: "#/$defs/typedDataset" }
    outputs:
      minItems: 1
      items:
        $ref: "#/$defs/typedDataset"
        properties:
          facets:
            required: [columnLineage]
            properties:
              columnLineage:
                $ref: https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet
                properties:
                  fields: { minProperties: 1 }
$defs:
  typedDataset:
    required: [facets]
    properties:
      facets:
        required: [schema]
        properties:
          schema:
            $ref: https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet
            required: [fields]
            properties:
              fields:
                minItems: 1
                items: { required: [name, type] }
```

## Example: `stg_orders` completion

```json
{
  "eventType": "COMPLETE",
  "eventTime": "2026-12-18T08:15:00Z",
  "producer": "https://example.org/orders-runner/1.0.0",
  "schemaURL": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent",
  "run": { "runId": "a0d420da-1f27-4e20-b919-12cb62e84c46" },
  "job": { "namespace": "orders.prod", "name": "stg_orders" },
  "inputs": [
    {
      "namespace": "postgres://warehouse.example.org:5432",
      "name": "shop.raw.orders",
      "facets": {
        "schema": {
          "_producer": "https://example.org/orders-runner/1.0.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet",
          "fields": [
            { "name": "order_id", "type": "BIGINT" },
            { "name": "amount_cents", "type": "BIGINT" }
          ]
        }
      }
    }
  ],
  "outputs": [
    {
      "namespace": "postgres://warehouse.example.org:5432",
      "name": "shop.staging.stg_orders",
      "facets": {
        "schema": {
          "_producer": "https://example.org/orders-runner/1.0.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet",
          "fields": [
            { "name": "order_id", "type": "BIGINT" },
            { "name": "amount", "type": "NUMERIC(20,2)" }
          ]
        },
        "columnLineage": {
          "_producer": "https://example.org/orders-runner/1.0.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet",
          "fields": {
            "order_id": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.example.org:5432",
                  "name": "shop.raw.orders",
                  "field": "order_id",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY" }
                  ]
                }
              ]
            },
            "amount": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.example.org:5432",
                  "name": "shop.raw.orders",
                  "field": "amount_cents",
                  "transformations": [
                    {
                      "type": "DIRECT",
                      "subtype": "TRANSFORMATION",
                      "description": "(amount_cents / 100.0)::numeric(20,2)",
                      "masking": false
                    }
                  ]
                }
              ]
            }
          }
        }
      }
    }
  ]
}
```

The second job must emit its **own** completion. Reuse the staging output's exact namespace, name and schema as its input. On `shop.mart.fct_revenue`, map `fields.revenue.inputFields` to `shop.staging.stg_orders` field `amount` with `DIRECT` / `AGGREGATION` and description `SUM(amount)`. The staging event alone proves only the first hop.

## Impact query

Run this read-only query **before the rename** against Marquez's PostgreSQL metadata database, not the orders warehouse. It targets Marquez 0.50.0's `lineage_events` table (`OpenLineageDao.createLineageEvent`) and PostgreSQL 14+ for `CYCLE`. Check the table contract on upgrades. Reading the events lets the walk start at a raw field that has never been an output; `ColumnLineageDao.getLineage` in this release seeds its graph from output fields.

Use the last successful snapshot per job in `orders.prod`. The two walks are independent: `downstream` finds consumers of the old name; `upstream` checks the sources of revenue. Each node is a three-part key, so identically named columns on other tables cannot match. A row-wide dependency conservatively affects every output field.

```sql
WITH RECURSIVE latest AS (
    SELECT DISTINCT ON (job_namespace, job_name)
           job_namespace, job_name, event_time, event::jsonb AS payload
    FROM lineage_events
    WHERE _event_type = 'RUN_EVENT' AND event_type = 'COMPLETE'
      AND job_namespace = 'orders.prod'
      AND event_time <= CURRENT_TIMESTAMP
    ORDER BY job_namespace, job_name, event_time DESC, run_uuid DESC
), edges AS (
    SELECT DISTINCT job_name, event_time,
           ARRAY[src->>'namespace', src->>'name', src->>'field'] AS source_key,
           ARRAY[output->>'namespace', output->>'name', field_name] AS target_key
    FROM latest
    CROSS JOIN LATERAL jsonb_array_elements(payload->'outputs') AS datasets(output)
    CROSS JOIN LATERAL jsonb_each(output #> '{facets,columnLineage,fields}')
        AS mappings(field_name, mapping)
    CROSS JOIN LATERAL jsonb_array_elements(
        (mapping->'inputFields') ||
        COALESCE(output #> '{facets,columnLineage,dataset}', '[]'::jsonb)
    ) AS dependencies(src)
), links(direction, from_key, to_key, job_name, event_time) AS (
    SELECT 'downstream', source_key, target_key, job_name, event_time FROM edges
    UNION ALL
    SELECT 'upstream', target_key, source_key, job_name, event_time FROM edges
), walk(direction, node, hops, via_job, observed_at) AS (
    VALUES
        ('downstream', ARRAY['postgres://warehouse.example.org:5432', 'shop.raw.orders', 'amount_cents'], 0, NULL::text, NULL::timestamptz),
        ('upstream', ARRAY['postgres://warehouse.example.org:5432', 'shop.mart.fct_revenue', 'revenue'], 0, NULL::text, NULL::timestamptz)
    UNION ALL
    SELECT walk.direction, links.to_key, walk.hops + 1, links.job_name, links.event_time
    FROM walk JOIN links ON links.direction = walk.direction AND links.from_key = walk.node
) CYCLE node SET is_cycle USING path
SELECT direction, MIN(hops) AS hops, via_job, node[1] AS namespace,
       node[2] AS dataset, node[3] AS field, observed_at
FROM walk
WHERE hops > 0 AND NOT is_cycle
GROUP BY direction, node, via_job, observed_at
ORDER BY direction, hops, namespace, dataset, field, via_job;
```

**Expected result for the example** (common namespace and timestamps omitted):

| Direction | Hops | Via job | Dataset | Field |
| --- | ---: | --- | --- | --- |
| downstream | 1 | `stg_orders` | `shop.staging.stg_orders` | `amount` |
| downstream | 2 | `fct_revenue` | `shop.mart.fct_revenue` | `revenue` |
| upstream | 1 | `fct_revenue` | `shop.staging.stg_orders` | `amount` |
| upstream | 2 | `stg_orders` | `shop.raw.orders` | `amount_cents` |

`order_id` has independent value lineage, though a failed staging job can delay the entire table. Check both completion times against the deployed models. A missing hop, stale snapshot or uninstrumented consumer means **unknown impact**, not a safe rename. To inspect a past release, replace `CURRENT_TIMESTAMP` with its pre-change cutoff within event retention. After rebuilding, repeat with the new source field and check that the same two outputs are reachable.
