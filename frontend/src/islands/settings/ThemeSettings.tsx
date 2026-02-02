import React, { useRef } from 'react';
import { useLanguage } from '../../context/LanguageContext';
import { useTheme } from '../../context/ThemeContext';
import { Sun, Moon, Palette, Download, Upload, RefreshCw, Zap } from 'lucide-react';

const ThemeSettings = () => {
    const { t } = useLanguage();
    const { theme, setTheme, setCustomTheme, toggleTheme } = useTheme();
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleDownloadExample = () => {
        window.location.href = '/themes/example-dark.json';
    };

    const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
        const file = event.target.files?.[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                try {
                    const json = JSON.parse(e.target?.result as string);
                    setCustomTheme(json);
                } catch (err) {
                    alert('Invalid JSON theme file');
                }
            };
            reader.readAsText(file);
        }
    };

    return (
        <div className="glass bg-card/40 rounded-3xl p-8 border border-border/40 shadow-2xl space-y-8 animate-fade-in">
            <div className="flex items-center gap-3 border-b border-border/40 pb-6">
                <Palette className="w-8 h-8 text-primary" />
                <div>
                    <h3 className="text-2xl font-bold font-heading">{t('nav.settings')}</h3>
                    <p className="text-muted-foreground text-sm">Customize your experience</p>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Mode Toggle */}
                <div className="space-y-4">
                    <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Appearance</label>
                    <div className="flex gap-4">
                        <button
                            onClick={() => setTheme('light')}
                            className={`flex-1 flex flex-col items-center gap-3 p-6 rounded-2xl border-2 transition-all ${theme === 'light' ? 'border-primary bg-primary/10' : 'border-border bg-card/20 hover:border-muted-foreground/30'
                                }`}
                        >
                            <Sun className={`w-8 h-8 ${theme === 'light' ? 'text-primary' : 'text-muted-foreground'}`} />
                            <span className="font-bold">Light</span>
                        </button>
                        <button
                            onClick={() => setTheme('dark')}
                            className={`flex-1 flex flex-col items-center gap-3 p-6 rounded-2xl border-2 transition-all ${theme === 'dark' ? 'border-primary bg-primary/10' : 'border-border bg-card/20 hover:border-muted-foreground/30'
                                }`}
                        >
                            <Moon className={`w-8 h-8 ${theme === 'dark' ? 'text-primary' : 'text-muted-foreground'}`} />
                            <span className="font-bold">Dark</span>
                        </button>
                    </div>
                </div>

                {/* Custom JSON Theme */}
                <div className="space-y-4">
                    <label className="text-sm font-bold uppercase tracking-widest text-muted-foreground">Custom Schema (JSON)</label>
                    <div className="bg-background/40 rounded-2xl p-6 border border-border/40 space-y-4">
                        <p className="text-sm text-muted-foreground">
                            Define your own colors using a JSON file.
                        </p>
                        <div className="flex flex-wrap gap-3">
                            <button
                                onClick={handleDownloadExample}
                                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-secondary text-secondary-foreground font-bold text-sm hover:bg-secondary/80 transition-colors"
                            >
                                <Download className="w-4 h-4" />
                                Example JSON
                            </button>
                            <button
                                onClick={() => fileInputRef.current?.click()}
                                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-primary text-primary-foreground font-bold text-sm hover:scale-105 transition-transform"
                            >
                                <Upload className="w-4 h-4" />
                                Upload Theme
                            </button>
                            <input
                                type="file"
                                ref={fileInputRef}
                                onChange={handleFileUpload}
                                accept=".json"
                                className="hidden"
                            />
                        </div>
                    </div>
                </div>
            </div>

            {theme === 'custom' && (
                <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-xl p-4 flex items-center justify-between">
                    <div className="flex items-center gap-3 text-emerald-500">
                        <Zap className="w-5 h-5" />
                        <span className="font-medium text-sm">Custom theme active!</span>
                    </div>
                    <button
                        onClick={() => setTheme('dark')}
                        className="text-emerald-500 text-xs font-bold hover:underline flex items-center gap-1"
                    >
                        <RefreshCw className="w-3 h-3" /> Reset
                    </button>
                </div>
            )}
        </div>
    );
};

export default ThemeSettings;
