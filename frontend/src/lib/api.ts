/**
 * REST API Client — centralized module for all backend API calls.
 * Uses VITE_API_BASE_URL from environment.
 *
 * Functions:
 *   - generateJob(formData: FormData) → Promise<GenerateResponse>
 *   - getJobs() → Promise<Job[]>
 *   - getJob(jobId: string) → Promise<Job>
 *   - getJobFiles(jobId: string) → Promise<Record<string, string>>
 *   - saveToModel(jobId: string, editedFiles: Record<string, string>) → Promise<SaveResponse>
 *   - uploadZip(jobId: string, zipFile: File) → Promise<SaveResponse>
 *   - getJobCost(jobId: string) → Promise<CostBreakdown>
 *   - getCostSummary() → Promise<CostSummary>
 *   - deleteJob(jobId: string) → Promise<void>
 *
 * Notes:
 *   - Base URL from: import.meta.env.VITE_API_BASE_URL
 *   - Global error handling extracts { "error": "...", "detail": "..." }
 *   - Never call fetch() directly from components — always use this module
 */

// const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// TODO: Implement all API functions listed above
// TODO: Add global error handling wrapper
// TODO: Export all functions
