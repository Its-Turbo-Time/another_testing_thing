import React from "react";
import {
  HomeIcon,
  CalendarIcon,
  CheckSquareIcon,
  UsersIcon,
  SettingsIcon,
  XIcon,
} from "lucide-react";

interface SidebarProps {
  isOpen: boolean;
  setIsOpen: (isOpen: boolean) => void;
  setCurrentPage: (page: string) => void;
}

export function Sidebar({ isOpen, setIsOpen, setCurrentPage }: SidebarProps) {
  const menuItems = [
    { icon: HomeIcon, label: "Dashboard", page: "dashboard" },
    { icon: CalendarIcon, label: "Meetings", page: "meetings" },
    { icon: CheckSquareIcon, label: "Action Items", page: "action-items" },
    { icon: UsersIcon, label: "Team", page: "team" },
    { icon: SettingsIcon, label: "Settings", page: "settings" },
  ];

  const handleNavigation = (page: string) => {
    setCurrentPage(page);
    if (window.innerWidth < 768) {
      setIsOpen(false);
    }
  };

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-20 bg-black bg-opacity-50 md:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
 fixed md:sticky top-0 left-0 z-30 h-full w-64 bg-white dark:bg-gray-800 
 transform transition-transform duration-200 ease-in-out
 ${isOpen ? "translate-x-0" : "-translate-x-full md:translate-x-0"}
 flex flex-col border-r border-gray-200 dark:border-gray-700
 `}
      >
        {/* Logo and close button */}
        <div
          className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700"
        >
          <div className="flex items-center space-x-2">
            <div
              className="w-8 h-8 bg-blue-600 rounded-md flex items-center justify-center"
            >
              <span className="text-white font-bold">
                M
              </span>
            </div>
            <span className="font-bold text-lg">
              Minutes Pro
            </span>
          </div>
          <button
            className="md:hidden text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
            onClick={() => setIsOpen(false)}
          >
            <XIcon className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-4">
          <ul className="space-y-2">
            {menuItems.map((item, index) => (
              <li key={index} id={`niuitu_${index}`}>
                <button
                  onClick={() => handleNavigation(item.page)}
                  className={`
 w-full flex items-center space-x-3 px-4 py-3 rounded-lg
 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors
 ${item.page === "dashboard" ? "bg-blue-50 text-blue-600 dark:bg-blue-900/30 dark:text-blue-400" : ""}
 `}
                  id={`oxg51n_${index}`}
                >
                  <item.icon className="h-5 w-5" id={`05vo0g_${index}`} />
                  <span id={`8no3ab_${index}`}>{item.label}</span>
                </button>
              </li>
            ))}
          </ul>
        </nav>

        {/* User profile */}
        <div
          className="p-4 border-t border-gray-200 dark:border-gray-700"
        >
          <div className="flex items-center space-x-3">
            <img
              src="https://github.com/yusufhilmi.png"
              alt="User profile"
              className="w-10 h-10 rounded-full"
            />

            <div>
              <p className="font-medium">
                Yusuf Hilmi
              </p>
              <p
                className="text-sm text-gray-500 dark:text-gray-400"
              >
                Board Secretary
              </p>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
