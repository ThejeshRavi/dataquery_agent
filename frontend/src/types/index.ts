
export interface Dataset {
  dataset_id: string
  filename: string
  table_name: string
  total_rows: number
  total_columns: number
  created_at: string
}

export type DataRecord = Record<string, unknown>

export interface ColumnProfile {
  column_name: string
  data_type: string
  total_values: number
  missing_values: number
  unique_values: number
  completeness_percentage: number
}

export interface DatasetProfile {
  initial_record_count: number
  total_columns: number
  total_cells: number
  missing_cells: number
  duplicate_records: number
  rows_with_missing_values: number
  completeness_percentage: number
  column_profiles: ColumnProfile[]
}

export interface RecordChange {
  record_id: number
  column: string
  change_type: string
  original_value: unknown
  modified_value: unknown
}

export interface Reconciliation {
  initial_record_count: number
  output_record_count: number
  retained_record_count: number
  excluded_record_count: number
  added_record_count: number
  modified_record_count: number
  unchanged_record_count: number
  modified_cell_count: number

  matched_record_count?: number | null
  unmatched_record_count?: number | null

  modified_record_ids: number[]
  excluded_record_ids: number[]
  added_record_ids: number[]

  added_columns: string[]
  removed_columns: string[]

  reconciliation_passed: boolean
  changes: RecordChange[]
}

export interface Verification {
  verification_passed?: boolean
  record_count_verified?: boolean
  record_ids_verified?: boolean
  schema_verified?: boolean
  lookup_values_verified?: boolean
  source_values_verified?: boolean
  unauthorized_changes_verified?: boolean
  transformation_values_verified?: boolean | null

  expected_record_count?: number
  actual_record_count?: number
  missing_record_count?: number
  unexpected_record_count?: number
  unauthorized_change_count?: number

  [key: string]: unknown
}

export interface AgentPlan {
  operation: string
  explanation: string
  conditions: DataRecord[]
  logic: string
  transformations: DataRecord[]
  lookup: DataRecord | null
}

export interface OperationResult {
  status: string
  operation: string

  dataset_id?: string
  source_dataset_id?: string
  lookup_dataset_id?: string

  output_dataset_id?: string
  operation_id?: string
  output_filename?: string
  persisted?: boolean

  initial_profile: DatasetProfile
  output_profile: DatasetProfile

  reconciliation: Reconciliation
  verification: Verification

  columns: string[]
  records: DataRecord[]

  preview_record_count: number
  preview_truncated: boolean
}

export interface ChatResponse {
  status: string
  message: string
  plan: AgentPlan | null
  result: OperationResult | null
  error: string | null
}

export interface HistoryRecord {
  operation_id: string
  source_dataset_id: string
  lookup_dataset_id?: string | null
  output_dataset_id: string
  operation_type: string
  user_message: string | null
  initial_record_count: number
  output_record_count: number
  modified_record_count: number
  created_at: string
}

export interface HistoryDetail extends HistoryRecord {
  operation_plan: DataRecord
  verification_report: Verification
  reconciliation_report: Reconciliation
}
