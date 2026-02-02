import React from 'react';
import type { Run } from '../../types/api';
import { Activity, Play, CheckCircle2, XCircle, Clock, DollarSign, ArrowRight, AlertCircle } from 'lucide-react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

interface RunCardProps {
    run: Run;
}

const RunCard: React.FC<RunCardProps> = ({ run }) => {
    const statusConfig = {
        pending: { color: 'bg-amber-500', text: 'Pending', icon: Clock },
        running: { color: 'bg-blue-500 animate-pulse', text: 'Running', icon: Play },
        completed: { color: 'bg-emerald-500', text: 'Completed', icon: CheckCircle2 },
        failed: { color: 'bg-destructive', text: 'Failed', icon: XCircle },
        cancelled: { color: 'bg-muted-foreground', text: 'Cancelled', icon: AlertCircle }
    };

    const config = statusConfig[run.status] || statusConfig.pending;
    const passRate = run.total_tasks > 0 ? (run.passed_tasks / run.total_tasks) * 100 : 0;

    return (
        <a href={`/runs/${run.id}`} className="glass bg-card/40 rounded-2xl p-6 border border-border/40 hover:bg-card/60 transition-all group cursor-pointer block">
            <div className="flex justify-between items-start mb-6">
                <div className="flex items-center gap-4">
                    <div className={cn("w-10 h-10 rounded-xl flex items-center justify-center text-white", config.color)}>
                        <config.icon className="w-5 h-5" />
                    </div>
                    <div>
                        <h4 className="font-bold group-hover:text-primary transition-colors">Run #{run.id.slice(0, 8)}</h4>
                        <div className="flex items-center gap-2 text-[10px] text-muted-foreground font-bold uppercase tracking-wider">
                            {run.dataset} • {new Date(run.created_at).toLocaleDateString()}
                        </div>
                    </div>
                </div>
                <div className="text-right">
                    <p className="text-lg font-bold text-primary">{Math.round(passRate)}%</p>
                    <p className="text-[10px] text-muted-foreground font-bold uppercase">Pass Rate</p>
                </div>
            </div>

            <div className="space-y-4 mb-6">
                <div className="w-full h-2 bg-background/50 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-primary shadow-[0_0_10px_rgba(var(--primary),0.5)] transition-all duration-1000"
                        style={{ width: `${(run.completed_tasks / (run.total_tasks || 1)) * 100}%` }}
                    />
                </div>

                <div className="grid grid-cols-3 gap-2">
                    <div className="bg-background/40 p-2 rounded-lg text-center">
                        <p className="text-[10px] text-muted-foreground uppercase font-bold">Tasks</p>
                        <p className="text-sm font-bold">{run.completed_tasks}/{run.total_tasks}</p>
                    </div>
                    <div className="bg-background/40 p-2 rounded-lg text-center">
                        <p className="text-[10px] text-muted-foreground uppercase font-bold">Cost</p>
                        <p className="text-sm font-bold">${run.total_cost.toFixed(2)}</p>
                    </div>
                    <div className="bg-background/40 p-2 rounded-lg text-center">
                        <p className="text-[10px] text-muted-foreground uppercase font-bold">Duration</p>
                        <p className="text-sm font-bold">{run.avg_duration ? `${run.avg_duration.toFixed(1)}m` : '-'}</p>
                    </div>
                </div>
            </div>

            <div className="flex items-center justify-between pt-2 border-t border-border/10">
                <span className="text-xs font-bold text-muted-foreground">CLICK TO VIEW TRACES</span>
                <ArrowRight className="w-4 h-4 text-muted-foreground group-hover:text-primary group-hover:translate-x-1 transition-all" />
            </div>
        </a>
    );
};

export default RunCard;
