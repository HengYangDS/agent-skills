# Column-level lineage for raw.orders → stg_orders → fct_revenue

Answer target: which datasets, columns and jobs break if `raw.orders.amount_cents` is renamed.

## Scope and assumptions

No pipeline repository exists in this workspace. The model SQL below is the assumed
minimal shape used to make the event and the expected result concrete; swap in the real
column lists and the event/query shapes stay the same.

```sql
-- raw.orders: order_id BIGINT, customer_id BIGINT, order_date DATE,
--             currency TEXT, amount_cents BIGINT, status TEXT

-- models/staging/stg_orders.sql
select order_id, customer_id, order_date, currency, amount_cents, status
from raw.orders
where status <> 'deleted';

-- models/marts/fct_revenue.sql
select order_date, currency,
       sum(amount_cents) as gross_revenue_cents,
       count(distinct order_id) as order_count
from stg_orders
group by 1, 2;
```

Naming used in every event below:

| Kind | Namespace | Name |
|---|---|---|
| Dataset (raw) | `warehouse` | `warehouse.raw.orders` |
| Dataset (staging) | `warehouse` | `warehouse.staging.stg_orders` |
| Dataset (mart) | `warehouse` | `warehouse.marts.fct_revenue` |
| Job | `dbt` | `warehouse.stg_orders`, `warehouse.fct_revenue` |

The namespace is a plain word, not a URI, so Marquez's `nodeId` syntax
(`datasetField:<namespace>:<dataset>:<field>`) stays unambiguous.

## Capture design

- `dbt-ol` (package `openlineage-dbt`) wraps `dbt run` and posts START/COMPLETE/Schema
  events to Marquez for every model.
- dbt-ol does not compute the per-column input mapping for plain SQL models. A small
  post-run step parses each compiled model (`target/compiled/**/<model>.sql`) with
  sqlglot and attaches the `columnLineage` facet to the output dataset of the COMPLETE
  event. The facet is derived from SQL, never hand-written.
- Marquez stores the events; the impact query runs against a normalized edge table
  rebuilt from the stored `columnLineage` facets (section 3.2).

```bash
export OPENLINEAGE_URL=http://marquez:5000
export OPENLINEAGE_NAMESPACE=dbt
dbt-ol run --select stg_orders fct_revenue
```

## 1. Event schema

JSON Schema (draft 2020-12) for the subset of the OpenLineage RunEvent this pipeline
emits. Field names and facet shape follow `ColumnLineageDatasetFacet` 1-2-0 and
OpenLineage 2-0-2.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://warehouse.local/schemas/orders-lineage-event.json",
  "title": "OpenLineage RunEvent with columnLineage facet (orders pipeline)",
  "type": "object",
  "required": ["eventType", "eventTime", "producer", "schemaURL", "run", "job", "inputs", "outputs"],
  "additionalProperties": false,
  "properties": {
    "eventType": { "enum": ["START", "RUNNING", "COMPLETE", "FAIL", "ABORT"] },
    "eventTime": { "type": "string", "format": "date-time" },
    "producer": { "type": "string", "format": "uri" },
    "schemaURL": { "type": "string", "format": "uri" },
    "run": {
      "type": "object",
      "required": ["runId"],
      "additionalProperties": false,
      "properties": { "runId": { "type": "string", "format": "uuid" } }
    },
    "job": {
      "type": "object",
      "required": ["namespace", "name"],
      "additionalProperties": false,
      "properties": {
        "namespace": { "type": "string", "minLength": 1 },
        "name": { "type": "string", "minLength": 1 }
      }
    },
    "inputs": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/dataset" } },
    "outputs": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/dataset" } }
  },
  "$defs": {
    "dataset": {
      "type": "object",
      "required": ["namespace", "name"],
      "additionalProperties": false,
      "properties": {
        "namespace": { "type": "string", "minLength": 1 },
        "name": { "type": "string", "minLength": 1 },
        "facets": {
          "type": "object",
          "properties": {
            "schema": { "$ref": "#/$defs/schemaFacet" },
            "columnLineage": { "$ref": "#/$defs/columnLineageFacet" }
          },
          "additionalProperties": true
        }
      }
    },
    "schemaFacet": {
      "type": "object",
      "required": ["_producer", "_schemaURL", "fields"],
      "properties": {
        "_producer": { "type": "string" },
        "_schemaURL": { "type": "string" },
        "fields": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["name", "type"],
            "properties": {
              "name": { "type": "string" },
              "type": { "type": "string" },
              "description": { "type": "string" }
            }
          }
        }
      }
    },
    "columnLineageFacet": {
      "type": "object",
      "required": ["_producer", "_schemaURL", "fields"],
      "properties": {
        "_producer": { "type": "string" },
        "_schemaURL": { "const": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json" },
        "fields": {
          "type": "object",
          "description": "Key is an output column of this dataset; value lists every input column that produces it.",
          "additionalProperties": {
            "type": "object",
            "required": ["inputFields"],
            "properties": {
              "inputFields": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/inputField" } }
            }
          }
        },
        "dataset": {
          "type": "array",
          "description": "Input columns that affect the whole dataset (filter, join, group by).",
          "items": { "$ref": "#/$defs/inputField" }
        }
      }
    },
    "inputField": {
      "type": "object",
      "required": ["namespace", "name", "field", "transformations"],
      "properties": {
        "namespace": { "type": "string", "description": "Input dataset namespace" },
        "name": { "type": "string", "description": "Input dataset name" },
        "field": { "type": "string", "description": "Input column name" },
        "transformations": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "required": ["type", "subtype"],
            "properties": {
              "type": { "enum": ["DIRECT", "INDIRECT"] },
              "subtype": {
                "enum": ["IDENTITY", "TRANSFORMATION", "AGGREGATION", "JOIN", "GROUP_BY",
                         "FILTER", "SORT", "WINDOW", "CONDITIONAL"]
              },
              "description": { "type": "string" },
              "masking": { "type": "boolean" }
            }
          }
        }
      }
    }
  }
}
```

How an impact answer reads off the facet:

- `DIRECT` + `IDENTITY`: the output copies the input value; renaming the input breaks the model that reads it.
- `DIRECT` + `TRANSFORMATION` / `AGGREGATION`: the output is derived from the input; a rename either breaks the model or silently changes the metric.
- `INDIRECT` (`FILTER`, `JOIN`, `GROUP_BY`, `SORT`, `CONDITIONAL`): the input column is named in a clause; a rename breaks the model too.

## 2. Example event: the stg_orders model

COMPLETE event emitted when `warehouse.stg_orders` finishes. The lineage payload is the
`columnLineage` facet on the output dataset.

```json
{
  "eventType": "COMPLETE",
  "eventTime": "2026-12-19T03:15:42.118Z",
  "producer": "https://github.com/OpenLineage/OpenLineage/tree/1.27.0/integration/dbt",
  "schemaURL": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent",
  "run": { "runId": "6f1c0e2a-5b8d-4c1a-9f2e-8a7b3d4c5e6f" },
  "job": { "namespace": "dbt", "name": "warehouse.stg_orders" },
  "inputs": [
    {
      "namespace": "warehouse",
      "name": "warehouse.raw.orders",
      "facets": {
        "schema": {
          "_producer": "https://github.com/OpenLineage/OpenLineage/tree/1.27.0/integration/dbt",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json",
          "fields": [
            { "name": "order_id", "type": "BIGINT" },
            { "name": "customer_id", "type": "BIGINT" },
            { "name": "order_date", "type": "DATE" },
            { "name": "currency", "type": "TEXT" },
            { "name": "amount_cents", "type": "BIGINT" },
            { "name": "status", "type": "TEXT" }
          ]
        }
      }
    }
  ],
  "outputs": [
    {
      "namespace": "warehouse",
      "name": "warehouse.staging.stg_orders",
      "facets": {
        "schema": {
          "_producer": "https://github.com/OpenLineage/OpenLineage/tree/1.27.0/integration/dbt",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/SchemaDatasetFacet.json",
          "fields": [
            { "name": "order_id", "type": "BIGINT" },
            { "name": "customer_id", "type": "BIGINT" },
            { "name": "order_date", "type": "DATE" },
            { "name": "currency", "type": "TEXT" },
            { "name": "amount_cents", "type": "BIGINT" },
            { "name": "status", "type": "TEXT" }
          ]
        },
        "columnLineage": {
          "_producer": "https://github.com/acme/warehouse-lineage/tree/v1.0.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json",
          "fields": {
            "order_id": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "order_id",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            },
            "customer_id": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "customer_id",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            },
            "order_date": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "order_date",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            },
            "currency": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "currency",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            },
            "amount_cents": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "amount_cents",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            },
            "status": {
              "inputFields": [{
                "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "status",
                "transformations": [{ "type": "DIRECT", "subtype": "IDENTITY", "masking": false }]
              }]
            }
          },
          "dataset": [
            {
              "namespace": "warehouse", "name": "warehouse.raw.orders", "field": "status",
              "transformations": [{
                "type": "INDIRECT", "subtype": "FILTER",
                "description": "WHERE status <> 'deleted'", "masking": false
              }]
            }
          ]
        }
      }
    }
  ]
}
```

The fct_revenue event has the same shape with `stg_orders.amount_cents →
fct_revenue.gross_revenue_cents` as `DIRECT/AGGREGATION`.

## 3. Impact query: rename of `raw.orders.amount_cents`

### 3.1 Live graph from Marquez

```bash
curl -sG 'http://marquez:5000/api/v1/column-lineage' \
  --data-urlencode 'nodeId=datasetField:warehouse:warehouse.raw.orders:amount_cents' \
  --data-urlencode 'depth=20' \
  --data-urlencode 'withDownstream=true'
```

Use this for interactive exploration. For a reproducible list (CI gate, change ticket),
run 3.2.

### 3.2 SQL over the normalized column-lineage table

One row per (job, output column, input column) edge, rebuilt from the stored
`columnLineage` facets on each COMPLETE event:

```sql
CREATE TABLE column_lineage_edge (
    job_namespace          text NOT NULL,
    job_name               text NOT NULL,
    input_namespace        text NOT NULL,
    input_dataset          text NOT NULL,
    input_column           text NOT NULL,
    output_namespace       text NOT NULL,
    output_dataset         text NOT NULL,
    output_column          text NOT NULL,   -- '*' = whole output dataset (facet `dataset` entries)
    transformation_type    text NOT NULL,   -- DIRECT | INDIRECT
    transformation_subtype text,            -- IDENTITY | AGGREGATION | FILTER | ...
    last_run_id            uuid NOT NULL,
    last_event_time        timestamptz NOT NULL,
    PRIMARY KEY (job_namespace, job_name,
                 input_namespace, input_dataset, input_column,
                 output_namespace, output_dataset, output_column)
);
```

Facet `dataset[]` entries (a column that affects the whole dataset, e.g. a `FILTER`) are
stored with `output_column = '*'`; a `*` row fans out to every edge that reads the dataset.

Downstream impact of renaming `warehouse.raw.orders.amount_cents` (PostgreSQL, the
Marquez metadata store):

```sql
WITH RECURSIVE impact AS (
    SELECT
        e.output_namespace, e.output_dataset, e.output_column,
        e.job_namespace, e.job_name,
        e.transformation_type, e.transformation_subtype,
        1 AS depth,
        ARRAY[e.output_namespace || ':' || e.output_dataset || '.' || e.output_column] AS path
    FROM column_lineage_edge e
    WHERE e.input_namespace = 'warehouse'
      AND e.input_dataset   = 'warehouse.raw.orders'
      AND e.input_column    = 'amount_cents'
    UNION ALL
    SELECT
        e.output_namespace, e.output_dataset, e.output_column,
        e.job_namespace, e.job_name,
        e.transformation_type, e.transformation_subtype,
        i.depth + 1,
        i.path || ARRAY[e.output_namespace || ':' || e.output_dataset || '.' || e.output_column]
    FROM impact i
    JOIN column_lineage_edge e
      ON  e.input_namespace = i.output_namespace
      AND e.input_dataset   = i.output_dataset
      AND (i.output_column = '*' OR e.input_column = i.output_column)
    WHERE i.depth < 10
      AND NOT (e.output_namespace || ':' || e.output_dataset || '.' || e.output_column) = ANY(i.path)
)
SELECT DISTINCT ON (output_namespace, output_dataset, output_column)
       output_namespace AS namespace,
       output_dataset   AS dataset,
       output_column    AS column_name,   -- '*' = the whole dataset is affected (e.g. a filter column)
       job_namespace,
       job_name,
       transformation_type,
       transformation_subtype,
       depth,
       path
FROM impact
ORDER BY output_namespace, output_dataset, output_column, depth;
```

### Expected result for the assumed models

| depth | dataset.column | job | transformation |
|---|---|---|---|
| 1 | `warehouse.staging.stg_orders.amount_cents` | `dbt` / `warehouse.stg_orders` | DIRECT / IDENTITY |
| 2 | `warehouse.marts.fct_revenue.gross_revenue_cents` | `dbt` / `warehouse.fct_revenue` | DIRECT / AGGREGATION |

Rename in that order: `raw.orders.amount_cents` → `stg_orders.amount_cents` →
`fct_revenue.gross_revenue_cents`. Any row returned by the query whose SQL still names
the old column fails on the next run; the `transformation_type` and `subtype` say why.

## Limits

- The model SQL is assumed (no repository in this workspace); the expected-result table
  depends on it. The event schema and the recursive query do not.
- The Marquez endpoint was not exercised here (no Marquez instance in this workspace);
  the schema and the example event were validated locally, and the SQL query was run on
  sample rows in DuckDB, not on PostgreSQL.
- dbt-ol emits `columnLineage` only where the adapter reports it; the sqlglot step covers
  the rest. Dynamic SQL, UDF bodies and stored procedures are not parsed.
