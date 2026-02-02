import React from 'react';
import type { Model } from '../../types/api';
import { Database, Shield, Zap, Info, MoreVertical } from 'lucide-react';

interface ModelCardProps {
    model: Model;
    onTest?: (id: string) => void;
}

const ModelCard: React.FC<ModelCardProps> = ({ model, onTest }) => {
    return (
        <div className="glass bg-card/40 rounded-2xl p-6 border border-border/40 hover:bg-card/60 transition-all group">
            <div className="flex justify-between items-start mb-6">
                <div className="flex items-center gap-4">
                    <div className="w-12 h-12 bg-primary/10 rounded-xl flex items-center justify-center text-primary">
                        <Database className="w-6 h-6" />
                    </div>
                    <div>
                        <h4 className="font-bold text-lg group-hover:text-primary transition-colors">{model.name}</h4>
                        <p className="text-xs text-muted-foreground uppercase font-bold tracking-wider">{model.provider} • {model.model_name}</p>
                    </div>
                </div>
                <button className="text-muted-foreground hover:text-foreground">
                    <MoreVertical className="w-5 h-5" />
                </button>
            </div>

            <div className="space-y-4 mb-6">
                <div className="grid grid-cols-2 gap-3">
                    <div className="bg-background/40 p-3 rounded-xl border border-border/20">
                        <p className="text-[10px] text-muted-foreground uppercase font-bold mb-1">Context</p>
                        <p className="text-sm font-bold">{model.capabilities.context_window / 1000}k tokens</p>
                    </div>
                    <div className="bg-background/40 p-3 rounded-xl border border-border/20">
                        <p className="text-[10px] text-muted-foreground uppercase font-bold mb-1">Status</p>
                        <div className="flex items-center gap-1.5">
                            <div className={`w-1.5 h-1.5 rounded-full ${model.is_active ? 'bg-emerald-500' : 'bg-muted-foreground'}`} />
                            <p className="text-sm font-bold">{model.is_active ? 'Active' : 'Inactive'}</p>
                        </div>
                    </div>
                </div>

                <div className="flex flex-wrap gap-2">
                    {model.capabilities.function_calling && (
                        <span className="bg-blue-500/10 text-blue-500 text-[10px] font-bold px-2 py-1 rounded-md border border-blue-500/20">
                            FUNC_CALL
                        </span>
                    )}
                    {model.capabilities.vision && (
                        <span className="bg-indigo-500/10 text-indigo-500 text-[10px] font-bold px-2 py-1 rounded-md border border-indigo-500/20">
                            VISION
                        </span>
                    )}
                </div>
            </div>

            <div className="flex gap-2">
                <button
                    onClick={() => onTest?.(model.id)}
                    className="flex-1 bg-secondary text-secondary-foreground text-xs font-bold py-2.5 rounded-xl hover:bg-secondary/80 transition-colors flex items-center justify-center gap-2"
                >
                    <Zap className="w-3.5 h-3.5" />
                    Test
                </button>
                <button className="px-3 bg-background/40 text-muted-foreground border border-border/40 rounded-xl hover:bg-background/60 transition-colors">
                    <Info className="w-4 h-4" />
                </button>
            </div>
        </div>
    );
};

export default ModelCard;
