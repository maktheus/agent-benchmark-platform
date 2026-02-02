import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import type { TaskExecution, ExecutionStep } from '../../types/api';
import { MessageSquare, Terminal, Eye, ChevronDown, ChevronRight, CheckCircle2, XCircle, Code, Clock, Box } from 'lucide-react';

interface TraceViewerProps {
    execution: TaskExecution;
    steps: ExecutionStep[];
}

const TraceViewer: React.FC<TraceViewerProps> = ({ execution, steps }) => {
    const [expandedSteps, setExpandedSteps] = useState<Record<string, boolean>>(
        steps.reduce((acc, step) => ({ ...acc, [step.id]: true }), {})
    );

    const toggleStep = (id: string) => {
        setExpandedSteps((prev: Record<string, boolean>) => ({ ...prev, [id]: !prev[id] }));
    };

    const stepIconMap = {
        thought: { icon: MessageSquare, color: 'text-indigo-400', bg: 'bg-indigo-500/10' },
        action: { icon: Terminal, color: 'text-amber-400', bg: 'bg-amber-500/10' },
        observation: { icon: Eye, color: 'text-emerald-400', bg: 'bg-emerald-500/10' },
    };

    return (
        <div className="space-y-8 animate-fade-in pb-20">
            {/* Execution Summary Header */}
            <div className="glass bg-card/60 p-8 rounded-3xl border border-border/40 flex flex-col md:flex-row justify-between gap-8 relative overflow-hidden">
                <div className="space-y-4 relative z-10">
                    <div className="flex items-center gap-4">
                        <div className={`w-14 h-14 rounded-2xl flex items-center justify-center ${execution.status === 'success' ? 'bg-emerald-500/10 text-emerald-500' : 'bg-destructive/10 text-destructive'
                            }`}>
                            {execution.status === 'success' ? (
                                <CheckCircle2 className="w-8 h-8" />
                            ) : (
                                <XCircle className="w-8 h-8" />
                            )}
                        </div>
                        <div>
                            <h2 className="text-2xl font-bold font-heading">Task: {execution.task_id}</h2>
                            <p className="text-xs text-muted-foreground uppercase font-black tracking-widest flex items-center gap-2">
                                <span className={`w-2 h-2 rounded-full ${execution.status === 'success' ? 'bg-emerald-500' : 'bg-destructive'}`} />
                                {execution.status}
                            </p>
                        </div>
                    </div>
                    <div className="flex gap-8">
                        <div className="flex flex-col">
                            <span className="text-[10px] text-muted-foreground uppercase font-bold tracking-tighter">Duration</span>
                            <span className="text-sm font-bold flex items-center gap-1.5"><Clock className="w-3.5 h-3.5" /> {execution.duration.toFixed(1)}s</span>
                        </div>
                        <div className="flex flex-col">
                            <span className="text-[10px] text-muted-foreground uppercase font-bold tracking-tighter">Cost</span>
                            <span className="text-sm font-bold flex items-center gap-1.5"><span className="text-primary">$</span> {execution.cost.toFixed(4)}</span>
                        </div>
                        <div className="flex flex-col">
                            <span className="text-[10px] text-muted-foreground uppercase font-bold tracking-tighter">Engine</span>
                            <span className="text-sm font-bold flex items-center gap-1.5"><Box className="w-3.5 h-3.5 text-indigo-400" /> SWE-agent</span>
                        </div>
                    </div>
                </div>

                {execution.patch && (
                    <div className="flex items-center relative z-10">
                        <button className="bg-primary text-primary-foreground px-8 py-4 rounded-2xl font-bold shadow-xl shadow-primary/20 hover:scale-105 transition-all flex items-center gap-3">
                            <Code className="w-5 h-5" />
                            Review Solution Patch
                        </button>
                    </div>
                )}

                <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 blur-3xl -mr-20 -mt-20 rounded-full"></div>
            </div>

            {/* Trajectory Steps */}
            <div className="space-y-4">
                <div className="flex items-center justify-between px-2">
                    <h3 className="text-xl font-bold font-heading uppercase tracking-tight">Execution Trajectory</h3>
                    <div className="flex gap-2">
                        <button
                            onClick={() => setExpandedSteps(steps.reduce((acc, s) => ({ ...acc, [s.id]: true }), {}))}
                            className="text-[10px] font-bold text-muted-foreground hover:text-primary transition-colors px-2 py-1"
                        >
                            EXPAND ALL
                        </button>
                        <button
                            onClick={() => setExpandedSteps({})}
                            className="text-[10px] font-bold text-muted-foreground hover:text-primary transition-colors px-2 py-1"
                        >
                            COLLAPSE ALL
                        </button>
                    </div>
                </div>

                <div className="relative pl-10 space-y-6 before:absolute before:left-5 before:top-2 before:bottom-2 before:w-[2px] before:bg-gradient-to-b before:from-primary/40 before:via-border/40 before:to-transparent">
                    {steps.map((step, index) => {
                        const config = stepIconMap[step.step_type];
                        const isExpanded = expandedSteps[step.id];

                        return (
                            <div key={step.id} className="relative group/step">
                                <div className={cn(
                                    "absolute -left-12 top-1 w-10 h-10 rounded-xl border border-border/40 flex items-center justify-center z-10 shadow-sm transition-all group-hover/step:scale-110",
                                    config.bg, config.color
                                )}>
                                    <config.icon className="w-4 h-4" />
                                </div>

                                <div className={cn(
                                    "glass bg-card/40 rounded-3xl border border-border/40 overflow-hidden transition-all duration-300",
                                    isExpanded ? "shadow-lg bg-card/60" : "hover:bg-card/50"
                                )}>
                                    <button
                                        onClick={() => toggleStep(step.id)}
                                        className="w-full flex items-center justify-between p-5 px-8 transition-colors"
                                    >
                                        <div className="flex items-center gap-4">
                                            <span className="text-[10px] font-black text-muted-foreground uppercase opacity-30">#{step.step_number}</span>
                                            <span className={cn("font-black text-xs uppercase tracking-widest", config.color)}>
                                                {step.step_type}
                                            </span>
                                            {step.action && (
                                                <span className="text-xs font-mono font-medium text-muted-foreground bg-background/40 px-3 py-1 rounded-lg border border-border/20">
                                                    {step.action}
                                                </span>
                                            )}
                                        </div>
                                        <div className="flex items-center gap-3">
                                            <span className="text-[10px] text-muted-foreground font-bold">2.4s</span>
                                            {isExpanded ? <ChevronDown className="w-4 h-4 text-muted-foreground" /> : <ChevronRight className="w-4 h-4 text-muted-foreground" />}
                                        </div>
                                    </button>

                                    {isExpanded && (
                                        <div className="p-8 pt-2 border-t border-border/20 animate-fade-in overflow-hidden">
                                            {step.step_type === 'action' && step.input_data && (
                                                <div className="bg-background/80 rounded-2xl p-5 font-mono text-xs mb-6 border border-border/40 shadow-inner overflow-x-auto">
                                                    <pre className="text-amber-200/90 leading-relaxed">
                                                        {typeof step.input_data === 'string' ? step.input_data : JSON.stringify(step.input_data, null, 2)}
                                                    </pre>
                                                </div>
                                            )}

                                            <div className="prose prose-invert prose-sm max-w-none text-foreground/90 leading-relaxed font-sans">
                                                <ReactMarkdown components={{
                                                    code: ({ node, ...props }) => (
                                                        <code {...props} className="bg-background/60 p-1 px-2 rounded-md font-mono text-primary-foreground border border-border/20" />
                                                    ),
                                                    pre: ({ node, ...props }) => (
                                                        <pre {...props} className="bg-background/80 p-5 rounded-2xl border border-border/40 font-mono text-xs my-4 shadow-inner overflow-x-auto" />
                                                    )
                                                }}>
                                                    {step.output_data}
                                                </ReactMarkdown>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};

export default TraceViewer;

// Helper to merge classes
function cn(...inputs: any[]) {
    return inputs.filter(Boolean).join(' ');
}
