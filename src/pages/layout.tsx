import React, { useState, useEffect } from "react";
import { Sidebar } from "(components)/sidebar";
import { Header } from "(components)/header";
import { ThemeToggle } from "(components)/theme-toggle";

interface LayoutProps {
  children: React.ReactNode;
  setCurrentPage: (page: string) => void;
}

export default function Layout({ children, setCurrentPage }: LayoutProps) {
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  // Check system preference for dark mode
  useEffect(() => {
    if (
      window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: dark)").matches
    ) {
      setIsDarkMode(true);
    }
  }, []);

  // Toggle dark mode
  const toggleDarkMode = () => {
    setIsDarkMode(!isDarkMode);
  };

  // Toggle sidebar on mobile
  const toggleSidebar = () => {
    setIsSidebarOpen(!isSidebarOpen);
  };

  return (
    <div className={`${isDarkMode ? "dark" : ""} min-h-screen`}>
      <div
        className="flex h-screen bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100"
      >
        <Sidebar
          isOpen={isSidebarOpen}
          setIsOpen={setIsSidebarOpen}
          setCurrentPage={setCurrentPage}
        />

        <div className="flex flex-col flex-1 overflow-hidden">
          <Header
            toggleSidebar={toggleSidebar}
            toggleDarkMode={toggleDarkMode}
            isDarkMode={isDarkMode}
          />

          <main className="flex-1 overflow-y-auto p-4 md:p-6">
            {children}
          </main>
        </div>
      </div>
    </div>
  );
}
