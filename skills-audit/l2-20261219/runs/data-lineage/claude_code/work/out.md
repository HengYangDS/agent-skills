# Column-level lineage for the orders pipeline

Pipeline: `raw.orders` → `stg_orders` (dbt) → `fct_revenue` (dbt). Question to answer: what breaks if
`raw.orders.amount_cents` is renamed.

Assumed, replace with your real values: the warehouse is PostgreSQL at `warehouse:5432`, database `analytics`,
schemas `raw`, `staging`, `marts`; dbt runs through `dbt-ol`; the model SQL in section 3 is illustrative.

## 1. Capture

```bash
# openlineage-dbt >= 1.25.0 (column lineage parsed from compiled SQL); Marquez 0.50.0 or later
export OPENLINEAGE_URL=http://marquez:5000
export OPENLINEAGE_NAMESPACE=orders_pipeline   # job namespace
dbt docs generate                              # writes target/catalog.json -> schema facets
dbt-ol run --select +fct_revenue               # one START and one COMPLETE/FAIL event per model
```

Dataset identity follows the OpenLineage naming spec: namespace `postgres://warehouse:5432`, name
`analytics.<schema>.<table>`. Marquez uses both as its namespace and dataset name.

Three facts about Marquez decide the design (read in Marquez's source, `main`, on 2026-12-19):

1. **A column edge is stored only if Marquez already knows both fields.** The output field must be in the
   output's `schema` facet, and the input field must be a field of the input dataset version the run read;
   otherwise the edge is dropped (`OpenLineageDao.upsertColumnLineage`). `raw.orders` is never written by a
   job, so its fields reach Marquez only through `schema` facets on inputs. Without `catalog.json` the events
   still arrive but no column lineage is stored, so the profile in section 2 requires `schema` on every
   dataset. With the command order above, `catalog.json` describes tables as they were before the run, so a
   column a model adds is captured one run later.
2. **Marquez stores `fields.<column>.inputFields` only.** The per-input `transformations` and the facet-level
   `dataset` list (filter, join, group-by uses) are not kept in its `column_lineage` table; they stay in the raw
   event in `lineage_events`. Query 4b reads them there.
3. **`GET /api/v1/column-lineage` cannot start from a source column.** Its query starts from edges whose
   output is the requested field; `raw.orders.amount_cents` is never an output, so the graph is empty
   (Marquez's test `testGetLineageWhenNoLineageForColumn`). The impact query therefore runs as SQL on
   Marquez's PostgreSQL database.

## 2. Event schema

A profile over the OpenLineage 2-0-2 `RunEvent`: every standard rule applies, plus warehouse-style names,
a `schema` facet on every dataset, and a `columnLineage` facet on every output of a `COMPLETE` event. In CI,
run the models with `OPENLINEAGE__TRANSPORT__TYPE=file` and validate each emitted event against it. One rule
JSON Schema cannot express: every `inputFields` entry must name a field listed in that input's `schema` facet
(fact 1).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://lineage.example.internal/schemas/orders-run-event/1-0-0.json",
  "title": "OpenLineage RunEvent profile for the orders pipeline",
  "allOf": [
    {
      "$ref": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent"
    },
    {
      "type": "object",
      "required": ["eventType", "inputs", "outputs"],
      "properties": {
        "eventType": {
          "enum": ["START", "RUNNING", "COMPLETE", "FAIL", "ABORT"]
        },
        "inputs": { "items": { "$ref": "#/$defs/warehouseDataset" } },
        "outputs": { "items": { "$ref": "#/$defs/warehouseDataset" } }
      },
      "if": { "properties": { "eventType": { "const": "COMPLETE" } } },
      "then": {
        "properties": {
          "outputs": {
            "minItems": 1,
            "items": {
              "properties": {
                "facets": {
                  "required": ["columnLineage"],
                  "properties": {
                    "columnLineage": {
                      "$ref": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet"
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  ],
  "$defs": {
    "warehouseDataset": {
      "type": "object",
      "required": ["namespace", "name", "facets"],
      "properties": {
        "namespace": {
          "type": "string",
          "pattern": "^postgres://[^/:]+:[0-9]+$"
        },
        "name": {
          "type": "string",
          "pattern": "^[a-z0-9_]+\\.[a-z0-9_]+\\.[a-z0-9_]+$"
        },
        "facets": {
          "type": "object",
          "required": ["schema"],
          "properties": {
            "schema": {
              "$ref": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet"
            }
          }
        }
      }
    }
  }
}
```

## 3. Example event: `stg_orders` run completed

Model SQL assumed for the example:

```sql
-- models/staging/stg_orders.sql
select
    order_id,
    customer_id,
    amount_cents / 100.0 as amount,
    currency,
    created_at           as ordered_at
from {{ source('raw', 'orders') }}
where status <> 'test'

-- models/marts/fct_revenue.sql
select
    date_trunc('day', ordered_at) as revenue_date,
    currency,
    sum(amount)                   as revenue,
    count(*)                      as order_count
from {{ ref('stg_orders') }}
group by 1, 2
```

The `COMPLETE` event for `stg_orders` (the job name is illustrative; the queries below do not depend on it):

```json
{
  "eventType": "COMPLETE",
  "eventTime": "2026-12-19T03:12:40.512Z",
  "producer": "https://github.com/OpenLineage/OpenLineage/tree/1.56.0/integration/dbt",
  "schemaURL": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent",
  "run": { "runId": "019b3a4e-7c1d-7f2a-9b8e-2f5d1c3a4b6e" },
  "job": {
    "namespace": "orders_pipeline",
    "name": "analytics.staging.stg_orders"
  },
  "inputs": [
    {
      "namespace": "postgres://warehouse:5432",
      "name": "analytics.raw.orders",
      "facets": {
        "schema": {
          "_producer": "https://github.com/OpenLineage/OpenLineage/tree/1.56.0/integration/dbt",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet",
          "fields": [
            { "name": "order_id", "type": "bigint" },
            { "name": "customer_id", "type": "bigint" },
            { "name": "amount_cents", "type": "bigint" },
            { "name": "currency", "type": "text" },
            { "name": "status", "type": "text" },
            { "name": "created_at", "type": "timestamp with time zone" }
          ]
        }
      }
    }
  ],
  "outputs": [
    {
      "namespace": "postgres://warehouse:5432",
      "name": "analytics.staging.stg_orders",
      "facets": {
        "schema": {
          "_producer": "https://github.com/OpenLineage/OpenLineage/tree/1.56.0/integration/dbt",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json#/$defs/SchemaDatasetFacet",
          "fields": [
            { "name": "order_id", "type": "bigint" },
            { "name": "customer_id", "type": "bigint" },
            { "name": "amount", "type": "numeric" },
            { "name": "currency", "type": "text" },
            { "name": "ordered_at", "type": "timestamp with time zone" }
          ]
        },
        "columnLineage": {
          "_producer": "https://github.com/OpenLineage/OpenLineage/tree/1.56.0/integration/dbt",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet",
          "fields": {
            "order_id": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse:5432",
                  "name": "analytics.raw.orders",
                  "field": "order_id",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY" }
                  ]
                }
              ]
            },
            "customer_id": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse:5432",
                  "name": "analytics.raw.orders",
                  "field": "customer_id",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY" }
                  ]
                }
              ]
            },
            "amount": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse:5432",
                  "name": "analytics.raw.orders",
                  "field": "amount_cents",
                  "transformations": [
                    {
                      "type": "DIRECT",
                      "subtype": "TRANSFORMATION",
                      "description": "amount_cents / 100.0",
                      "masking": false
                    }
                  ]
                }
              ]
            },
            "currency": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse:5432",
                  "name": "analytics.raw.orders",
                  "field": "currency",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY" }
                  ]
                }
              ]
            },
            "ordered_at": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse:5432",
                  "name": "analytics.raw.orders",
                  "field": "created_at",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY" }
                  ]
                }
              ]
            }
          },
          "dataset": [
            {
              "namespace": "postgres://warehouse:5432",
              "name": "analytics.raw.orders",
              "field": "status",
              "transformations": [
                {
                  "type": "INDIRECT",
                  "subtype": "FILTER",
                  "description": "status <> 'test'"
                }
              ]
            }
          ]
        }
      }
    }
  ]
}
```

## 4. Impact query: rename `raw.orders.amount_cents`

Run both on Marquez's PostgreSQL database. 4a follows values; 4b finds every job that names the column,
including uses that feed no output column.

**4a. Columns derived from `amount_cents`, at any depth, and the job that writes each.**

```sql
WITH RECURSIVE
edge AS (
  -- latest edge per (input field, output field), as Marquez's own lineage query picks it;
  -- shortcut: an edge a model no longer produces stays until its rows are deleted, so results can over-report
  SELECT DISTINCT ON (input_dataset_field_uuid, output_dataset_field_uuid)
         input_dataset_field_uuid AS src, output_dataset_field_uuid AS dst, output_dataset_version_uuid
  FROM column_lineage
  ORDER BY input_dataset_field_uuid, output_dataset_field_uuid, updated_at DESC
),
walk AS (
  SELECT e.dst, e.output_dataset_version_uuid, 1 AS depth, ARRAY[e.src, e.dst] AS path
  FROM edge e
  JOIN dataset_fields f ON f.uuid = e.src
  JOIN datasets d       ON d.uuid = f.dataset_uuid
  WHERE d.namespace_name = 'postgres://warehouse:5432'
    AND d.name = 'analytics.raw.orders'
    AND f.name = 'amount_cents'
  UNION ALL
  SELECT e.dst, e.output_dataset_version_uuid, w.depth + 1, w.path || e.dst
  FROM walk w
  JOIN edge e ON e.src = w.dst
  WHERE w.depth < 20 AND e.dst <> ALL (w.path)  -- depth cap and cycle guard
)
SELECT MIN(w.depth)                          AS depth,
       d.name                                AS dataset,
       f.name                                AS column_name,
       r.namespace_name || '/' || r.job_name AS written_by,
       CASE WHEN MIN(w.depth) = 1
            THEN 'writer reads amount_cents: fails on its next run'
            ELSE 'writer reads a derived column: stale' END AS on_rename
FROM walk w
JOIN dataset_fields f    ON f.uuid = w.dst
JOIN datasets d          ON d.uuid = f.dataset_uuid AND NOT d.is_hidden
JOIN dataset_versions dv ON dv.uuid = w.output_dataset_version_uuid
LEFT JOIN runs r         ON r.uuid = dv.run_uuid
GROUP BY d.name, f.name, r.namespace_name, r.job_name
ORDER BY depth, dataset, column_name;
```

**4b. Jobs whose latest completed run names `amount_cents` anywhere in its column lineage.**

```sql
-- shortcut: scans every event to find each job's latest; add an event_time bound when lineage_events grows large
SELECT job_namespace, job_name, event_time
FROM (
  SELECT DISTINCT ON (job_namespace, job_name) job_namespace, job_name, event_time, event
  FROM lineage_events
  WHERE event_type = 'COMPLETE'
  ORDER BY job_namespace, job_name, event_time DESC
) latest
WHERE jsonb_path_exists(
  event,
  '$.outputs[*].facets.columnLineage.** ? (@.namespace == $ns && @.name == $ds && @.field == $col)',
  '{"ns": "postgres://warehouse:5432", "ds": "analytics.raw.orders", "col": "amount_cents"}'
)
ORDER BY job_namespace, job_name;
```

Expected answer for this pipeline:

| Query       | Result                                                                  | Meaning                                               |
| ----------- | ----------------------------------------------------------------------- | ----------------------------------------------------- |
| 4a, depth 1 | `analytics.staging.stg_orders.amount`, written by the `stg_orders` job  | `stg_orders` fails: its SQL names `amount_cents`      |
| 4a, depth 2 | `analytics.marts.fct_revenue.revenue`, written by the `fct_revenue` job | `fct_revenue` is not rebuilt while `stg_orders` fails |
| 4b          | the `stg_orders` job                                                    | the only SQL to change with the rename                |

Outside these queries: consumers that emit no OpenLineage events (dashboards, notebooks, ad hoc SQL) are not
in Marquez. A model that reads `select *` does not fail on the rename; the new name passes through and the
models below it break instead, so 4a's `on_rename` label names the wrong model as failing. 4a also keeps edges from earlier runs (the
`shortcut:` comment), so it can list a column a model no longer derives; 4b reads each job's latest run only.

To browse the same path in Marquez, start from a derived column, not the source:

```bash
curl --get http://marquez:5000/api/v1/column-lineage \
  --data-urlencode 'nodeId=datasetField:postgres://warehouse:5432:analytics.staging.stg_orders:amount' \
  -d withDownstream=true -d depth=20
```
