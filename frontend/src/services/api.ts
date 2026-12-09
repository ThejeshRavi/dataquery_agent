
import axios from 'axios'

import type {
  Dataset,
  DatasetProfile,
  ChatResponse,
  HistoryRecord,
  HistoryDetail,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (Array.isArray(detail)) {
      return detail
        .map(item => item.msg || 'Validation error')
        .join(', ')
    }

    return error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'An unexpected error occurred.'
}

export async function checkHealth(): Promise<boolean> {
  const response = await axios.get('/health', {
    timeout: 5000,
  })

  return response.data.status === 'healthy'
}

export async function uploadDataset(file: File) {
  const formData = new FormData()

  formData.append('file', file)

  const response = await api.post('/upload', formData)

  return response.data
}

export async function getDatasets(): Promise<Dataset[]> {
  const response = await api.get('/datasets')

  return response.data.datasets
}

export async function getDatasetSchema(datasetId: string) {
  const response = await api.get(
    `/datasets/${datasetId}/schema`
  )

  return response.data
}

export async function getDatasetProfile(
  datasetId: string
): Promise<DatasetProfile> {
  const response = await api.get(
    `/datasets/${datasetId}/profile`
  )

  return response.data.profile ?? response.data
}

export async function askAgent(
  datasetId: string,
  message: string,
  lookupDatasetId?: string
): Promise<ChatResponse> {
  const response = await api.post('/chat', {
    dataset_id: datasetId,
    lookup_dataset_id: lookupDatasetId || null,
    message,
  })

  return response.data
}

export async function getHistory(): Promise<HistoryRecord[]> {
  const response = await api.get('/history')

  return response.data.operations
}

export async function getOperationDetails(
  operationId: string
): Promise<HistoryDetail> {
  const response = await api.get(
    `/history/${operationId}`
  )

  return response.data
}

export async function downloadDataset(
  datasetId: string,
  format: 'csv' | 'xlsx'
) {
  const response = await api.get(
    `/export/${datasetId}`,
    {
      params: { format },
      responseType: 'blob',
    }
  )

  const url = URL.createObjectURL(response.data)

  const link = document.createElement('a')

  link.href = url
  link.download =
    `dataset_${datasetId.slice(0, 8)}.${format}`

  document.body.appendChild(link)

  link.click()
  link.remove()

  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export default api
