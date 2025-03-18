import React from "react";
import { ThemeToggle } from "(components)/theme-toggle";
import { MenuIcon, BellIcon } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

interface HeaderProps {
  toggleSidebar: () => void;
  toggleDarkMode: () => void;
  isDarkMode: boolean;
}

export function Header({
  toggleSidebar,
  toggleDarkMode,
  isDarkMode,
}: HeaderProps) {
  return (
    <header
      className="sticky top-0 z-10 bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700"
    >
      <div className="flex items-center justify-between px-4 py-3">
        <button
          onClick={toggleSidebar}
          className="md:hidden p-2 rounded-md text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
        >
          <MenuIcon className="h-6 w-6" />
        </button>

        <div className="flex items-center space-x-4 ml-auto">
          {/* Notifications */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="relative"
              >
                <BellIcon className="h-5 w-5" />
                <Badge
                  className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 bg-red-500 text-white"
                >
                  3
                </Badge>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-80">
              <DropdownMenuLabel>Notifications</DropdownMenuLabel>
              <DropdownMenuSeparator />
              <div className="max-h-[300px] overflow-y-auto">
                {[1, 2, 3].map((item, index) => (
                  <DropdownMenuItem
                    key={item}
                    className="cursor-pointer py-3"
                    id={`9180a1_${index}`}
                  >
                    <div id={`0vp1zt_${index}`}>
                      <p className="font-medium" id={`mqzmir_${index}`}>
                        New action item assigned
                      </p>
                      <p
                        className="text-sm text-gray-500 dark:text-gray-400"
                        id={`ch16rh_${index}`}
                      >
                        You have been assigned a new action item for the Budget
                        Meeting.
                      </p>
                      <p
                        className="text-xs text-gray-400 dark:text-gray-500 mt-1"
                        id={`jcc9ck_${index}`}
                      >
                        10 minutes ago
                      </p>
                    </div>
                  </DropdownMenuItem>
                ))}
              </div>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                className="cursor-pointer justify-center text-blue-600 dark:text-blue-400"
              >
                View all notifications
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          {/* Theme toggle */}
          <ThemeToggle
            toggleDarkMode={toggleDarkMode}
            isDarkMode={isDarkMode}
          />

          {/* User profile */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                className="relative h-8 w-8 rounded-full"
              >
                <img
                  src="https://github.com/yusufhilmi.png"
                  alt="User profile"
                  className="h-8 w-8 rounded-full"
                />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuLabel>My Account</DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem>Profile</DropdownMenuItem>
              <DropdownMenuItem>Settings</DropdownMenuItem>
              <DropdownMenuItem>Help</DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem>Log out</DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </header>
  );
}
