import type { Model, Agent, Run, TaskExecution, ExecutionStep, ApiErrorResponse } from '../types/api';

const isTauri = typeof window !== 'undefined' && (window as any).__TAURI__;
const API_BASE_URL = (import.meta as any).env?.PUBLIC_API_URL || 'http://localhost:8000';

export class ApiError extends Error {
    constructor(
        public status: number,
        public code: string,
        message: string,
        public details?: any
    ) {
        super(message);
        this.name = 'ApiError';
    }
}

class ApiClient {
    private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
        const url = `${API_BASE_URL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        try {
            if (isTauri) {
                const { invoke } = await import('@tauri-apps/api/core');
                const method = options.method || 'GET';

                // Map methods to Tauri Rust commands
                const cmdMap: Record<string, string> = {
                    'GET': 'api_get',
                    'POST': 'api_post',
                    'PUT': 'api_put',
                    'DELETE': 'api_delete'
                };
                const cmd = cmdMap[method] || 'api_get';

                // In Tauri v2, invoke returns the result directly (which we serialized as JSON string in Rust)
                const responseString = await invoke(cmd, {
                    endpoint,
                    body: options.body ? (typeof options.body === 'string' ? options.body : JSON.stringify(options.body)) : undefined
                }) as string;

                return JSON.parse(responseString);
            } else {
                const response = await fetch(url, { ...options, headers });

                if (!response.ok) {
                    const errorData: ApiErrorResponse = await response.json().catch(() => ({
                        error: { code: 'UNKNOWN_ERROR', message: response.statusText }
                    }));

                    throw new ApiError(
                        response.status,
                        errorData.error.code,
                        errorData.error.message,
                        errorData.error.details
                    );
                }

                return response.json();
            }
        } catch (error) {
            if (error instanceof ApiError) throw error;

            throw new ApiError(
                0,
                'NETWORK_ERROR',
                error instanceof Error ? error.message : 'Network failure'
            );
        }
    }

    // Models
    async getModels(): Promise<Model[]> {
        const data = await this.request<{ models: Model[]; total: number }>('/api/models');
        return data.models;
    }

    async getModel(id: string): Promise<Model> {
        return this.request<Model>(`/api/models/${id}`);
    }

    async createModel(data: any): Promise<Model> {
        return this.request<Model>('/api/models', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async testModelCredentials(data: any): Promise<{ success: boolean; message: string; available_models?: string[] }> {
        return this.request('/api/models/test-credentials', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    // Agents
    async getAgents(): Promise<Agent[]> {
        const data = await this.request<{ agents: Agent[]; total: number }>('/api/agents');
        return data.agents;
    }

    async getAgent(id: string): Promise<Agent> {
        return this.request<Agent>(`/api/agents/${id}`);
    }

    async getTools(): Promise<any[]> {
        const data = await this.request<{ tools: any[] }>('/api/tools');
        return data.tools;
    }

    async createAgent(data: any): Promise<Agent> {
        return this.request<Agent>('/api/agents', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    // Runs
    async getRuns(): Promise<Run[]> {
        const data = await this.request<{ runs: Run[]; total: number }>('/api/runs');
        return data.runs;
    }

    async getRun(id: string): Promise<Run> {
        return this.request<Run>(`/api/runs/${id}`);
    }

    async createRun(data: any): Promise<Run> {
        return this.request<Run>('/api/runs', {
            method: 'POST',
            body: JSON.stringify(data),
        });
    }

    async getRunExecutions(runId: string): Promise<TaskExecution[]> {
        return this.request<TaskExecution[]>(`/api/runs/${runId}/executions`);
    }

    async getExecution(id: string): Promise<TaskExecution> {
        return this.request<TaskExecution>(`/api/executions/${id}`);
    }

    async getExecutionSteps(id: string): Promise<ExecutionStep[]> {
        return this.request<ExecutionStep[]>(`/api/executions/${id}/steps`);
    }
}

export const api = new ApiClient();
