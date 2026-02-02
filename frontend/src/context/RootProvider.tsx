import React from 'react';
import { ThemeProvider } from './ThemeContext';
import { LanguageProvider } from './LanguageContext';

export const RootProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    return (
        <LanguageProvider>
            <ThemeProvider>
                {children}
            </ThemeProvider>
        </LanguageProvider>
    );
};
