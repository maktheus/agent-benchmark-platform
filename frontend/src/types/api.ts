export interface Model {
  id: string;
  name: string;
  provider: 'openai' | 'anthropic' | 'ollama' | 'vllm';
  model_name: string;
  base_url?: string;
  capabilities: {
    function_calling: boolean;
    vision: boolean;
    context_window: number;
    max_output_tokens?: number;
    supports_seed?: boolean;
  };
  default_params: Record<string, any>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Agent {
  id: string;
  name: string;
  description?: string;
  model_id: string;
  system_prompt: string;
  tools: string[];
  policy_type: 'react' | 'plan_execute' | 'reflection' | 'simple' | 'swe-agent';
  policy_config: {
    max_steps: number;
    max_cost: number;
    timeout_seconds: number;
  };
  parameters: Record<string, any>;
  version: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Run {
  id: string;
  agent_id: string;
  dataset: string;
  dataset_version?: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  total_tasks: number;
  completed_tasks: number;
  passed_tasks: number;
  failed_tasks: number;
  error_tasks: number;
  total_cost: number;
  avg_duration?: number;
  started_at?: string;
  completed_at?: string;
  created_at: string;
}

export interface TaskExecution {
  id: string;
  run_id: string;
  task_id: string;
  status: 'success' | 'failure' | 'error' | 'timeout' | 'running' | 'pending';
  patch?: string;
  test_results?: any;
  cost: number;
  duration: number;
  steps_count: number;
  error_message?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
}

export interface ExecutionStep {
  id: string;
  execution_id: string;
  step_number: number;
  step_type: 'thought' | 'action' | 'observation';
  action?: string;
  input_data?: any;
  output_data?: string;
  created_at: string;
}

export interface ApiErrorResponse {
  error: {
    code: string;
    message: string;
    details?: any;
  };
}
