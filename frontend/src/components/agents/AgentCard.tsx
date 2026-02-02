import React from 'react';
import type { Agent } from '../../types/api';
import { Cpu, Box, Wrench, Shield, ArrowRight } from 'lucide-react';

interface AgentCardProps {
    agent: Agent;
}

const AgentCard: React.FC<AgentCardProps> = ({ agent }) => {
    return (
        <div className="glass bg-card/40 rounded-2xl p-6 border border-border/40 hover:bg-card/60 transition-all group flex flex-col h-full">
            <div className="flex justify-between items-start mb-6">
                <div className="flex items-center gap-4">
                    <div className="w-12 h-12 bg-indigo-500/10 rounded-xl flex items-center justify-center text-indigo-500 group-hover:bg-indigo-500 group-hover:text-white transition-all">
                        <Cpu className="w-6 h-6" />
                    </div>
                    <div>
                        <h4 className="font-bold text-lg group-hover:text-primary transition-colors">{agent.name}</h4>
                        <p className="text-xs text-muted-foreground uppercase font-bold tracking-wider">{agent.policy_type} • v{agent.version}</p>
                    </div>
                </div>
            </div>

            <div className="flex-1 space-y-4 mb-6">
                <p className="text-sm text-muted-foreground line-clamp-2 italic">
                    {agent.description || "No description provided."}
                </p>

                <div className="space-y-3">
                    <div className="flex items-center gap-2 text-xs font-bold text-muted-foreground">
                        <Wrench className="w-3.5 h-3.5" />
                        <span>Tools ({agent.tools.length}):</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                        {agent.tools.slice(0, 3).map(tool => (
                            <span key={tool} className="bg-background/40 border border-border/20 px-2 py-1 rounded text-[10px] font-medium">
                                {tool}
                            </span>
                        ))}
                        {agent.tools.length > 3 && (
                            <span className="text-[10px] text-muted-foreground">+{agent.tools.length - 3} more</span>
                        )}
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-3 pt-2">
                    <div className="bg-background/40 p-3 rounded-lg border border-border/10">
                        <div className="flex items-center gap-2 text-[10px] font-bold text-muted-foreground mb-1">
                            <Shield className="w-3 h-3" /> MAX COST
                        </div>
                        <p className="text-xs font-bold">${agent.policy_config.max_cost}</p>
                    </div>
                    <div className="bg-background/40 p-3 rounded-lg border border-border/10">
                        <div className="flex items-center gap-2 text-[10px] font-bold text-muted-foreground mb-1">
                            <Box className="w-3 h-3" /> MAX STEPS
                        </div>
                        <p className="text-xs font-bold">{agent.policy_config.max_steps}</p>
                    </div>
                </div>
            </div>

            <button className="w-full bg-primary/10 text-primary group-hover:bg-primary group-hover:text-white font-bold py-3 rounded-xl transition-all flex items-center justify-center gap-2">
                View Configuration
                <ArrowRight className="w-4 h-4" />
            </button>
        </div>
    );
};

export default AgentCard;
