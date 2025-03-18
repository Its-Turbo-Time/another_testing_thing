import React, { useState } from "react";
import {
  PlusIcon,
  MicIcon,
  FileTextIcon,
  CalendarIcon,
  XIcon,
} from "lucide-react";
import { Button } from "@/components/ui/button";

export function FloatingActionButton() {
  const [isOpen, setIsOpen] = useState(false);

  const toggleMenu = () => {
    setIsOpen(!isOpen);
  };

  const actions = [
    {
      icon: MicIcon,
      label: "Record Meeting",
      color:
        "bg-red-500 hover:bg-red-600 dark:bg-red-600 dark:hover:bg-red-700",
    },
    {
      icon: FileTextIcon,
      label: "New Minutes",
      color:
        "bg-blue-500 hover:bg-blue-600 dark:bg-blue-600 dark:hover:bg-blue-700",
    },
    {
      icon: CalendarIcon,
      label: "Schedule Meeting",
      color:
        "bg-green-500 hover:bg-green-600 dark:bg-green-600 dark:hover:bg-green-700",
    },
  ];

  return (
    <div
      className="fixed bottom-6 right-6 z-10 flex flex-col-reverse items-end space-y-reverse space-y-2"
    >
      {isOpen && (
        <>
          {/* Backdrop for mobile */}
          <div
            className="fixed inset-0 bg-black bg-opacity-20 z-0 md:hidden"
            onClick={toggleMenu}
          />

          {/* Action buttons */}
          {actions.map((action, index) => (
            <div
              key={index}
              className="flex items-center space-x-2 transition-all duration-200 ease-out"
              style={{
                opacity: isOpen ? 1 : 0,
                transform: `translateY(${isOpen ? 0 : 20}px)`,
                transitionDelay: `${index * 50}ms`,
              }}
              id={`ldudko_${index}`}
            >
              <Button
                className="shadow-lg text-white font-medium px-4 py-2 rounded-full"
                variant="default"
                id={`p962is_${index}`}
              >
                {action.label}
              </Button>
              <Button
                className={`shadow-lg text-white ${action.color} rounded-full h-12 w-12`}
                size="icon"
                id={`69499n_${index}`}
              >
                <action.icon className="h-5 w-5" id={`kpcpww_${index}`} />
              </Button>
            </div>
          ))}
        </>
      )}

      {/* Main FAB button */}
      <Button
        onClick={toggleMenu}
        className={`shadow-lg rounded-full h-14 w-14 transition-all duration-300 ${
          isOpen
            ? "bg-gray-700 hover:bg-gray-800 dark:bg-gray-600 dark:hover:bg-gray-700"
            : "bg-blue-600 hover:bg-blue-700 dark:bg-blue-700 dark:hover:bg-blue-800"
        }`}
        size="icon"
      >
        {isOpen ? (
          <XIcon className="h-6 w-6 text-white" />
        ) : (
          <PlusIcon className="h-6 w-6 text-white" />
        )}
      </Button>
    </div>
  );
}
