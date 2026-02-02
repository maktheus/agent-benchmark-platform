import React, { useState, useEffect } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import { api } from '../../lib/api';
import type { Model } from '../../types/api';
import { X, Cpu, Database, Wrench, Settings2, Shield, Loader2, Save, Wand2 } from 'lucide-react';

interface AgentBuilderProps {
    onSuccess: () => void;
    onCancel: () => void;
}

const AgentBuilder: React.FC<AgentBuilderProps> = ({ onSuccess, onCancel }) => {
    const { t } = useLanguage();
    const [loading, setLoading] = useState(false);
    const [models, setModels] = useState<Model[]>([]);
    const [loadingModels, setLoadingModels] = useState(true);

    const [formData, setFormData] = useState({
        name: '',
        description: '',
        model_id: '',
        system_prompt: 'You are a helpful and efficient software engineering assistant...',
        tools: [] as string[],
        policy_type: 'react',
        policy_config: {
            max_steps: 30,
            max_cost: 2.0,
            timeout_seconds: 1200
        },
        parameters: {}
    });

    const [availableTools, setAvailableTools] = useState<{ name: string; description: string }[]>([]);
    const [loadingResources, setLoadingResources] = useState(true);

    useEffect(() => {
        const fetchResources = async () => {
            setLoadingResources(true);
            try {
                const [modelsData, toolsData] = await Promise.all([
                    api.getModels(),
                    api.getTools()
                ]);
                setModels(modelsData);
                setAvailableTools(toolsData);

                if (modelsData.length > 0) {
                    setFormData(prev => ({ ...prev, model_id: modelsData[0].id }));
                }
            } catch (error) {
                console.error("Failed to fetch resources", error);
            } finally {
                setLoadingResources(false);
            }
        };
        fetchResources();
    }, []);

    const toggleTool = (toolName: string) => {
        setFormData(prev => ({
            ...prev,
            tools: prev.tools.includes(toolName)
                ? prev.tools.filter(t => t !== toolName)
                : [...prev.tools, toolName]
        }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!formData.name || !formData.model_id) return;

        setLoading(true);
        try {
            await api.createAgent(formData);
            onSuccess();
        } catch (error: any) {
            console.error("Failed to build agent", error);
            alert(error.message || "Failed to build agent");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-background/80 backdrop-blur-sm animate-fade-in">
            <div className="glass bg-card/90 rounded-3xl w-full max-w-4xl border border-border/40 shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
                <div className="flex justify-between items-center p-6 border-b border-border/40">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center text-indigo-500">
                            <Cpu className="w-6 h-6" />
                        </div>
                        <h3 className="text-xl font-bold font-heading">Agent Builder</h3>
                    </div>
                    <button onClick={onCancel} className="text-muted-foreground hover:text-foreground p-2 rounded-full hover:bg-muted/20 transition-all">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto p-8 lg:p-12 scrollbar-hide">
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
                        {/* Left Column: Identity & Logic */}
                        <div className="space-y-8">
                            <div className="space-y-6">
                                <h4 className="text-sm font-bold uppercase tracking-widest text-primary flex items-center gap-2">
                                    <Wand2 className="w-4 h-4" /> Identity & Logic
                                </h4>

                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-muted-foreground uppercase">Agent Name</label>
                                    <input
                                        required
                                        value={formData.name}
                                        onChange={e => setFormData({ ...formData, name: e.target.value })}
                                        placeholder="e.g. CodeMaster-7b"
                                        className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                                    />
                                </div>

                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-muted-foreground uppercase">System Prompt</label>
                                    <textarea
                                        required
                                        rows={6}
                                        value={formData.system_prompt}
                                        onChange={e => setFormData({ ...formData, system_prompt: e.target.value })}
                                        className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all resize-none text-sm leading-relaxed"
                                    />
                                </div>

                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-muted-foreground uppercase">Base Model</label>
                                    <div className="relative">
                                        <Database className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                                        <select
                                            value={formData.model_id}
                                            onChange={e => setFormData({ ...formData, model_id: e.target.value })}
                                            disabled={loadingResources}
                                            className="w-full bg-background/40 border border-border/40 rounded-xl pl-12 pr-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all appearance-none"
                                        >
                                            {models.map(m => (
                                                <option key={m.id} value={m.id}>{m.name} ({m.provider})</option>
                                            ))}
                                            {models.length === 0 && <option value="">No models registered</option>}
                                        </select>
                                    </div>
                                </div>
                            </div>

                            <div className="space-y-6">
                                <h4 className="text-sm font-bold uppercase tracking-widest text-emerald-500 flex items-center gap-2">
                                    <Wrench className="w-4 h-4" /> Capabilities (Tools)
                                </h4>
                                <div className="grid grid-cols-1 gap-3">
                                    {availableTools.map(tool => (
                                        <button
                                            key={tool.name}
                                            type="button"
                                            onClick={() => toggleTool(tool.name)}
                                            className={`flex items-center justify-between p-4 rounded-xl border-2 transition-all ${formData.tools.includes(tool.name)
                                                ? 'border-emerald-500 bg-emerald-500/10'
                                                : 'border-border/40 bg-background/20 hover:border-border'
                                                }`}
                                        >
                                            <div className="text-left">
                                                <p className="font-bold text-sm">{tool.name}</p>
                                                <p className="text-[10px] text-muted-foreground">{tool.description}</p>
                                            </div>
                                            <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${formData.tools.includes(tool.name) ? 'bg-emerald-500 border-emerald-500' : 'border-border'
                                                }`}>
                                                {formData.tools.includes(tool.name) && <Save className="w-3 h-3 text-white" />}
                                            </div>
                                        </button>
                                    ))}
                                </div>
                            </div>
                        </div>

                        {/* Right Column: Execution Policy */}
                        <div className="space-y-8">
                            <div className="space-y-6">
                                <h4 className="text-sm font-bold uppercase tracking-widest text-amber-500 flex items-center gap-2">
                                    <Settings2 className="w-4 h-4" /> Execution Policy
                                </h4>

                                <div className="space-y-2">
                                    <label className="text-xs font-bold text-muted-foreground uppercase">Engine Policy</label>
                                    <div className="grid grid-cols-2 gap-3">
                                        {['react', 'swe-agent'].map(policy => (
                                            <button
                                                key={policy}
                                                type="button"
                                                onClick={() => setFormData({ ...formData, policy_type: policy as any })}
                                                className={`p-4 rounded-xl border-2 transition-all text-sm font-bold ${formData.policy_type === policy
                                                    ? 'border-amber-500 bg-amber-500/10 text-amber-500'
                                                    : 'border-border/40 bg-background/20'
                                                    }`}
                                            >
                                                {policy === 'react' ? 'ReAct (Default)' : 'SWE-agent'}
                                            </button>
                                        ))}
                                    </div>
                                </div>

                                <div className="grid grid-cols-1 gap-6 bg-background/20 p-6 rounded-2xl border border-border/40">
                                    <div className="space-y-4">
                                        <div className="flex justify-between items-center text-xs font-bold text-muted-foreground">
                                            <span className="flex items-center gap-2"><Shield className="w-3 h-3" /> MAX COST LIMIT</span>
                                            <span className="text-amber-500">${formData.policy_config.max_cost}</span>
                                        </div>
                                        <input
                                            type="range"
                                            min="0.5"
                                            max="10.0"
                                            step="0.5"
                                            value={formData.policy_config.max_cost}
                                            onChange={e => setFormData({
                                                ...formData,
                                                policy_config: { ...formData.policy_config, max_cost: parseFloat(e.target.value) }
                                            })}
                                            className="w-full accent-amber-500 h-1.5 bg-background rounded-full cursor-pointer"
                                        />
                                    </div>

                                    <div className="space-y-4">
                                        <div className="flex justify-between items-center text-xs font-bold text-muted-foreground">
                                            <span className="flex items-center gap-2"><Settings2 className="w-3 h-3" /> MAX STEPS</span>
                                            <span className="text-amber-500">{formData.policy_config.max_steps}</span>
                                        </div>
                                        <input
                                            type="range"
                                            min="5"
                                            max="100"
                                            step="5"
                                            value={formData.policy_config.max_steps}
                                            onChange={e => setFormData({
                                                ...formData,
                                                policy_config: { ...formData.policy_config, max_steps: parseInt(e.target.value) }
                                            })}
                                            className="w-full accent-amber-500 h-1.5 bg-background rounded-full cursor-pointer"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Preview Box */}
                            <div className="mt-12 bg-indigo-500/5 border border-indigo-500/20 rounded-3xl p-8 relative overflow-hidden group">
                                <div className="relative z-10 space-y-4">
                                    <h5 className="font-bold flex items-center gap-2 text-indigo-500">
                                        <Cpu className="w-4 h-4" /> Agent Configuration Summary
                                    </h5>
                                    <div className="text-xs space-y-2 text-muted-foreground leading-relaxed">
                                        <p>• Using <strong>{models.find(m => m.id === formData.model_id)?.name || 'selecting...'}</strong> logic</p>
                                        <p>• {formData.tools.length} active tools for filesystem and research</p>
                                        <p>• {formData.policy_type.toUpperCase()} execution engine</p>
                                        <p>• Budget capped at <strong>${formData.policy_config.max_cost}</strong></p>
                                    </div>
                                </div>
                                <Cpu className="absolute -bottom-6 -right-6 w-32 h-32 text-indigo-500/5 group-hover:scale-110 transition-transform duration-700" />
                            </div>
                        </div>
                    </div>
                </form>

                <div className="p-8 border-t border-border/40 bg-background/50 flex justify-end gap-4">
                    <button
                        type="button"
                        onClick={onCancel}
                        className="px-8 py-3 rounded-xl font-bold hover:bg-muted/20 transition-all"
                    >
                        Discard
                    </button>
                    <button
                        onClick={handleSubmit}
                        disabled={loading || !formData.name || !formData.model_id}
                        className="bg-primary text-primary-foreground px-12 py-3 rounded-xl font-bold shadow-xl shadow-primary/20 hover:scale-105 transition-all flex items-center gap-3 disabled:opacity-50 disabled:scale-100"
                    >
                        {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />}
                        Compile & Save Agent
                    </button>
                </div>
            </div>
        </div>
    );
};

export default AgentBuilder;
