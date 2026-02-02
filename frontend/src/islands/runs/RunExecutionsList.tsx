import React, { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import type { TaskExecution } from '../../types/api';
import { CheckCircle2, XCircle, AlertCircle, Clock, Search, ArrowRight, ChevronRight } from 'lucide-react';

interface RunExecutionsListProps {
    runId: string;
}

const RunExecutionsList: React.FC<RunExecutionsListProps> = ({ runId }) => {
    const [executions, setExecutions] = useState<TaskExecution[]>([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');

    useEffect(() => {
        const fetchExecutions = async () => {
            try {
                const data = await api.getRunExecutions(runId);
                setExecutions(data);
            } catch (error) {
                console.error("Failed to fetch executions", error);
            } finally {
                setLoading(false);
            }
        };
        fetchExecutions();
    }, [runId]);

    const filtered = executions.filter(e => e.task_id.toLowerCase().includes(search.toLowerCase()));

    if (loading) return <div className="text-center py-20 animate-pulse">Loading executions...</div>;

    return (
        <div className="space-y-8 animate-fade-in">
            <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
                <div>
                    <div className="flex items-center gap-2 text-sm font-bold text-primary uppercase tracking-widest mb-1">
                        <Clock className="w-4 h-4" /> Benchmark Run #{runId.slice(0, 8)}
                    </div>
                    <h1 className="text-4xl font-bold font-heading mb-2 tracking-tight">Task Executions</h1>
                    <p className="text-muted-foreground italic">Detailed results for every individual task in this run.</p>
                </div>
                <div className="flex bg-card/40 border border-border/40 rounded-xl p-4 gap-8">
                    <div className="text-center">
                        <p className="text-[10px] text-muted-foreground font-bold uppercase">Success</p>
                        <p className="text-lg font-bold text-emerald-500">{executions.filter(e => e.status === 'success').length}</p>
                    </div>
                    <div className="text-center border-l border-border/20 pl-8">
                        <p className="text-[10px] text-muted-foreground font-bold uppercase">Failed</p>
                        <p className="text-lg font-bold text-destructive">{executions.filter(e => e.status !== 'success').length}</p>
                    </div>
                </div>
            </header>

            <div className="relative group">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-primary transition-colors" />
                <input
                    type="text"
                    placeholder="Search by task ID..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="w-full pl-12 pr-4 py-4 bg-card/40 border border-border/40 rounded-2xl focus:ring-2 focus:ring-primary/20 focus:border-primary outline-none transition-all"
                />
            </div>

            <div className="grid grid-cols-1 gap-4">
                {filtered.map(exec => (
                    <a
                        key={exec.id}
                        href={`/runs/${runId}/${exec.id}`}
                        className="glass bg-card/40 p-6 rounded-2xl border border-border/40 hover:bg-card/60 transition-all flex items-center justify-between group"
                    >
                        <div className="flex items-center gap-4">
                            {exec.status === 'success' ? (
                                <CheckCircle2 className="w-6 h-6 text-emerald-500" />
                            ) : (
                                <XCircle className="w-6 h-6 text-destructive" />
                            )}
                            <div>
                                <h4 className="font-bold group-hover:text-primary transition-all">{exec.task_id}</h4>
                                <p className="text-xs text-muted-foreground">{exec.steps_count} steps • {exec.duration.toFixed(1)}s</p>
                            </div>
                        </div>

                        <div className="flex items-center gap-6">
                            <div className="text-right">
                                <p className="text-sm font-bold font-mono">${exec.cost.toFixed(4)}</p>
                                <p className="text-[10px] text-muted-foreground font-bold uppercase">Cost</p>
                            </div>
                            <ChevronRight className="w-5 h-5 text-muted-foreground group-hover:text-primary group-hover:translate-x-1 transition-all" />
                        </div>
                    </a>
                ))}
            </div>
        </div>
    );
};

export default RunExecutionsList;
