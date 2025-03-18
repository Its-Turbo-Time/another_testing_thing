import React from "react";
import { SearchIcon, XIcon } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

interface SearchBarProps {
  searchQuery: string;
  setSearchQuery: (query: string) => void;
  placeholder?: string;
}

export function SearchBar({
  searchQuery,
  setSearchQuery,
  placeholder = "Search...",
}: SearchBarProps) {
  const handleClear = () => {
    setSearchQuery("");
  };

  return (
    <div className="relative w-full max-w-md">
      <div
        className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none"
      >
        <SearchIcon className="h-4 w-4 text-gray-400" />
      </div>

      <Input
        type="text"
        placeholder={placeholder}
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
        className="pl-10 pr-10 py-2 w-full bg-gray-100 dark:bg-gray-800 border-gray-200 dark:border-gray-700 focus:ring-blue-500 focus:border-blue-500"
      />

      {searchQuery && (
        <Button
          variant="ghost"
          size="icon"
          onClick={handleClear}
          className="absolute inset-y-0 right-0 flex items-center pr-3"
        >
          <XIcon className="h-4 w-4 text-gray-400" />
        </Button>
      )}
    </div>
  );
}
