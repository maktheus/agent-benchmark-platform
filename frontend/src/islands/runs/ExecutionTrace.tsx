import React, { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import type { TaskExecution, ExecutionStep } from '../../types/api';
import TraceViewer from '../../components/runs/TraceViewer';
import { AlertCircle, ChevronLeft } from 'lucide-react';

interface ExecutionTraceProps {
    executionId: string;
}

const ExecutionTrace: React.FC<ExecutionTraceProps> = ({ executionId }) => {
    const [execution, setExecution] = useState<TaskExecution | null>(null);
    const [steps, setSteps] = useState<ExecutionStep[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [execData, stepsData] = await Promise.all([
                    api.getExecution(executionId),
                    api.getExecutionSteps(executionId)
                ]);
                setExecution(execData);
                setSteps(stepsData);
            } catch (error) {
                console.error("Failed to fetch trace data", error);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [executionId]);

    if (loading) return <div className="text-center py-40 animate-pulse">Analyzing trace...</div>;
    if (!execution) return (
        <div className="text-center py-40 glass bg-card/20 rounded-3xl">
            <AlertCircle className="w-12 h-12 text-destructive mx-auto mb-4" />
            <h3 className="text-xl font-bold">Execution not found</h3>
            <p className="text-muted-foreground">The requested task trace could not be loaded.</p>
        </div>
    );

    return (
        <div className="space-y-8">
            <nav>
                <button
                    onClick={() => window.history.back()}
                    className="flex items-center gap-2 text-sm font-bold text-muted-foreground hover:text-primary transition-colors"
                >
                    <ChevronLeft className="w-4 h-4" /> Back to Run
                </button>
            </nav>

            <TraceViewer execution={execution} steps={steps} />
        </div>
    );
};

export default ExecutionTrace;
