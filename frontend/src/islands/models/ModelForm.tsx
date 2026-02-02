import React, { useState } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import { api } from '../../lib/api';
import { X, Database, Shield, Zap, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';

interface ModelFormProps {
    onSuccess: () => void;
    onCancel: () => void;
}

const ModelForm: React.FC<ModelFormProps> = ({ onSuccess, onCancel }) => {
    const { t } = useLanguage();
    const [loading, setLoading] = useState(false);
    const [testing, setTesting] = useState(false);
    const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);

    const [formData, setFormData] = useState({
        name: '',
        provider: 'openai',
        model_name: '',
        base_url: '',
        api_key: '',
        capabilities: {
            function_calling: true,
            vision: false,
            context_window: 128000,
            max_output_tokens: 4096,
            supports_seed: true
        },
        default_params: {}
    });

    const validateForm = () => {
        if (!formData.name) return { success: false, message: 'Display Name is required.' };
        if (!formData.model_name) return { success: false, message: 'Model Name (ID) is required.' };
        if (['openai', 'anthropic'].includes(formData.provider) && !formData.api_key) {
            return { success: false, message: 'API Key is required for this provider.' };
        }
        if (['ollama', 'vllm'].includes(formData.provider) && !formData.base_url) {
            return { success: false, message: 'Base URL is required for this provider.' };
        }
        return { success: true, message: '' };
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        const validation = validateForm();
        if (!validation.success) {
            setTestResult(validation);
            return;
        }
        setLoading(true);
        try {
            await api.createModel(formData);
            onSuccess();
        } catch (error: any) {
            console.error("Failed to create model", error);
            setTestResult({ success: false, message: error.message || "Failed to create model" });
        } finally {
            setLoading(false);
        }
    };

    const testConnection = async () => {
        const validation = validateForm();
        if (!validation.success) {
            setTestResult(validation);
            return;
        }

        setTesting(true);
        setTestResult(null);
        try {
            const result = await api.testModelCredentials(formData);
            setTestResult({
                success: result.success,
                message: result.message + (result.available_models ? ` Found ${result.available_models.length} models.` : '')
            });
        } catch (error: any) {
            setTestResult({ success: false, message: error.message || 'Connection failed.' });
        } finally {
            setTesting(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-background/80 backdrop-blur-sm animate-fade-in">
            <div className="glass bg-card/90 rounded-3xl w-full max-w-2xl border border-border/40 shadow-2xl overflow-hidden">
                <div className="flex justify-between items-center p-6 border-b border-border/40">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-primary/10 rounded-xl flex items-center justify-center text-primary">
                            <Database className="w-6 h-6" />
                        </div>
                        <h3 className="text-xl font-bold font-heading">Add New Model</h3>
                    </div>
                    <button onClick={onCancel} className="text-muted-foreground hover:text-foreground p-2 rounded-full hover:bg-muted/20 transition-all">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-8 space-y-6 max-h-[70vh] overflow-y-auto">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="space-y-2">
                            <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Display Name</label>
                            <input
                                required
                                value={formData.name}
                                onChange={e => setFormData({ ...formData, name: e.target.value })}
                                placeholder="e.g. GPT-4o Production"
                                className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                            />
                        </div>
                        <div className="space-y-2">
                            <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Provider</label>
                            <select
                                value={formData.provider}
                                onChange={e => setFormData({ ...formData, provider: e.target.value })}
                                className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                            >
                                <option value="openai">OpenAI</option>
                                <option value="anthropic">Anthropic</option>
                                <option value="ollama">Ollama</option>
                                <option value="vllm">vLLM</option>
                            </select>
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Model Name (ID)</label>
                        <input
                            required
                            value={formData.model_name}
                            onChange={e => setFormData({ ...formData, model_name: e.target.value })}
                            placeholder="e.g. gpt-4o or llama3"
                            className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                        />
                    </div>

                    {(formData.provider === 'ollama' || formData.provider === 'vllm') && (
                        <div className="space-y-2 animate-in fade-in slide-in-from-top-1">
                            <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Base URL</label>
                            <input
                                required
                                value={formData.base_url}
                                onChange={e => setFormData({ ...formData, base_url: e.target.value })}
                                placeholder={formData.provider === 'ollama' ? 'http://localhost:11434' : 'http://localhost:8000/v1'}
                                className="w-full bg-background/40 border border-border/40 rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                            />
                        </div>
                    )}

                    <div className="space-y-2">
                        <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">API Key</label>
                        <div className="relative">
                            <Shield className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                            <input
                                type="password"
                                required
                                value={formData.api_key}
                                onChange={e => setFormData({ ...formData, api_key: e.target.value })}
                                placeholder="sk-..."
                                className="w-full bg-background/40 border border-border/40 rounded-xl pl-12 pr-4 py-3 outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                            />
                        </div>
                    </div>

                    <div className="space-y-4 pt-4 border-t border-border/20">
                        <h4 className="font-bold flex items-center gap-2">
                            <Zap className="w-4 h-4 text-amber-500" />
                            Capabilities
                        </h4>
                        <div className="grid grid-cols-2 gap-4">
                            <label className="flex items-center gap-3 cursor-pointer group">
                                <input
                                    type="checkbox"
                                    checked={formData.capabilities.function_calling}
                                    onChange={e => setFormData({
                                        ...formData,
                                        capabilities: { ...formData.capabilities, function_calling: e.target.checked }
                                    })}
                                    className="w-5 h-5 rounded-md border-border bg-background accent-primary"
                                />
                                <span className="text-sm font-medium group-hover:text-primary transition-colors">Function Calling</span>
                            </label>
                            <label className="flex items-center gap-3 cursor-pointer group">
                                <input
                                    type="checkbox"
                                    checked={formData.capabilities.vision}
                                    onChange={e => setFormData({
                                        ...formData,
                                        capabilities: { ...formData.capabilities, vision: e.target.checked }
                                    })}
                                    className="w-5 h-5 rounded-md border-border bg-background accent-primary"
                                />
                                <span className="text-sm font-medium group-hover:text-primary transition-colors">Vision Support</span>
                            </label>
                        </div>
                    </div>

                    {testResult && (
                        <div className={`p-4 rounded-xl flex items-center gap-3 animate-fade-in ${testResult.success ? 'bg-emerald-500/10 text-emerald-500' : 'bg-destructive/10 text-destructive'
                            }`}>
                            {testResult.success ? <CheckCircle2 className="w-5 h-5" /> : <AlertCircle className="w-5 h-5" />}
                            <span className="text-sm font-bold">{testResult.message}</span>
                        </div>
                    )}
                </form>

                <div className="p-6 border-t border-border/40 bg-background/50 flex flex-wrap gap-4">
                    <button
                        type="button"
                        onClick={testConnection}
                        disabled={testing || loading}
                        className="flex-1 px-6 py-3 rounded-xl border border-border bg-card font-bold hover:bg-accent transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                        {testing ? <Loader2 className="w-5 h-5 animate-spin" /> : <Zap className="w-5 h-5" />}
                        Test Connection
                    </button>
                    <button
                        onClick={handleSubmit}
                        disabled={loading || testing}
                        className="flex-[2] bg-primary text-primary-foreground px-6 py-3 rounded-xl font-bold shadow-lg shadow-primary/20 hover:scale-[1.02] transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                        {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Database className="w-5 h-5" />}
                        Create Model Registry
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ModelForm;
