# Database

PostgreSQL + PostGIS. All models use UUID primary keys and (where relevant)
`created_at` / `updated_at` timestamps from `apps.core.models`.

## Entities & relationships

```
User (django.contrib.auth)
  └─ Farm (owner FK)                        boundary: MultiPolygon (SRID 4326)
       └─ Operation (farm FK)
            ├─ Flight (operation FK)
            │    └─ FlightImage (flight FK)  image FileField, EXIF/GPS fields
            └─ ProcessingJob (operation FK)
                 ├─ flights  (M2M → Flight, must share the operation)
                 └─ Product (processing_job FK)
                      └─ Analysis (product FK)
```

Deletes cascade down the hierarchy (deleting a Farm removes its operations,
flights, images, jobs, products and analyses).

## Key fields

| Model | Notable fields |
|---|---|
| Farm | `boundary` (MultiPolygon, 4326), `area_hectares` (computed) |
| Operation | `operation_type` (choices), `operation_date` |
| Flight | `flight_date`, `drone_model`, `flight_altitude`, `sensor_type` |
| FlightImage | `image`, `file_size`, `metadata` (JSON), `latitude/longitude/altitude`, `capture_timestamp` |
| ProcessingJob | `nodeodm_uuid`, `parameters` (JSON), `status`, `progress`, `logs`, `claimed_at` |
| Product | `product_type`, `output_file`, `preview_file`, `crs`, `spatial_metadata` (JSON) |
| Analysis | `analysis_type`, `parameters`/`statistics` (JSON), `status`, `result_file` |

## Status enums

- **ProcessingJob.status**: pending → uploading → queued → processing →
  downloading → completed; or failed / cancelled.
- **Analysis.status**: pending → running → completed / failed.

## Projections

Vectors are normalized to EPSG:4326 for storage. Areas are computed in an
equal-area projection (EPSG:6933) for reliable square-metre/hectare values.
