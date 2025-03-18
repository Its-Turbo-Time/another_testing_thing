import React from "react";
import {
  CalendarIcon,
  ClockIcon,
  UsersIcon,
  CheckCircleIcon,
  AlertCircleIcon,
  ClipboardIcon,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

interface Meeting {
  id: string;
  title: string;
  description: string;
  scheduledDate: string;
  duration: number;
  attendees: number;
  status: string;
  type: string;
}

interface MeetingCardProps {
  meeting: Meeting;
}

export function MeetingCard({ meeting }: MeetingCardProps) {
  // Format date
  const formatDate = (dateString: string) => {
    const options: Intl.DateTimeFormatOptions = {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };

  // Format time
  const formatTime = (dateString: string) => {
    const options: Intl.DateTimeFormatOptions = {
      hour: "2-digit",
      minute: "2-digit",
    };
    return new Date(dateString).toLocaleTimeString(undefined, options);
  };

  // Get status badge color
  const getStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return (
          <Badge
            className="bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300"
          >
            <CheckCircleIcon className="h-3 w-3 mr-1" />
            Completed
          </Badge>
        );

      case "needs-review":
        return (
          <Badge
            className="bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-300"
          >
            <ClipboardIcon className="h-3 w-3 mr-1" />
            Needs Review
          </Badge>
        );

      case "upcoming":
        return (
          <Badge
            className="bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-300"
          >
            <CalendarIcon className="h-3 w-3 mr-1" />
            Upcoming
          </Badge>
        );

      default:
        return (
          <Badge
            className="bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-300"
          >
            {status}
          </Badge>
        );
    }
  };

  // Get type badge color
  const getTypeBadge = (type: string) => {
    switch (type) {
      case "board":
        return (
          <Badge
            variant="outline"
            className="border-purple-300 text-purple-700 dark:border-purple-700 dark:text-purple-400"
          >
            Board
          </Badge>
        );

      case "committee":
        return (
          <Badge
            variant="outline"
            className="border-blue-300 text-blue-700 dark:border-blue-700 dark:text-blue-400"
          >
            Committee
          </Badge>
        );

      case "general":
        return (
          <Badge
            variant="outline"
            className="border-green-300 text-green-700 dark:border-green-700 dark:text-green-400"
          >
            General
          </Badge>
        );

      default:
        return (
          <Badge variant="outline">
            {type}
          </Badge>
        );
    }
  };

  // Determine if meeting is happening now
  const isHappeningNow = () => {
    const now = new Date();
    const meetingStart = new Date(meeting.scheduledDate);
    const meetingEnd = new Date(
      meetingStart.getTime() + meeting.duration * 60000,
    );
    return now >= meetingStart && now <= meetingEnd;
  };

  return (
    <Card
      className="overflow-hidden transition-all hover:shadow-md"
    >
      {isHappeningNow() && (
        <div
          className="bg-red-500 text-white text-center py-1 text-xs font-medium"
        >
          HAPPENING NOW
        </div>
      )}

      <CardHeader className="pb-2">
        <div className="flex justify-between items-start">
          <CardTitle className="text-lg font-bold">
            {meeting.title}
          </CardTitle>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="24"
                  height="24"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="h-4 w-4"
                >
                  <circle cx="12" cy="12" r="1" />
                  <circle cx="12" cy="5" r="1" />
                  <circle cx="12" cy="19" r="1" />
                </svg>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem>View Details</DropdownMenuItem>
              <DropdownMenuItem>Edit Meeting</DropdownMenuItem>
              <DropdownMenuItem>Download Minutes</DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
        <div className="flex flex-wrap gap-2 mt-1">
          {getStatusBadge(meeting.status)}
          {getTypeBadge(meeting.type)}
        </div>
      </CardHeader>

      <CardContent className="pb-2">
        <p
          className="text-sm text-gray-500 dark:text-gray-400 line-clamp-2 mb-3"
        >
          {meeting.description}
        </p>

        <div className="space-y-2">
          <div className="flex items-center text-sm">
            <CalendarIcon
              className="h-4 w-4 mr-2 text-gray-500 dark:text-gray-400"
            />
            <span>{formatDate(meeting.scheduledDate)}</span>
          </div>

          <div className="flex items-center text-sm">
            <ClockIcon
              className="h-4 w-4 mr-2 text-gray-500 dark:text-gray-400"
            />
            <span>
              {formatTime(meeting.scheduledDate)} ({meeting.duration} min)
            </span>
          </div>

          <div className="flex items-center text-sm">
            <UsersIcon
              className="h-4 w-4 mr-2 text-gray-500 dark:text-gray-400"
            />
            <span>{meeting.attendees} Attendees</span>
          </div>
        </div>
      </CardContent>

      <CardFooter className="pt-2">
        {meeting.status === "needs-review" ? (
          <Button className="w-full" variant="default">
            Review Minutes
          </Button>
        ) : meeting.status === "upcoming" ? (
          <Button className="w-full" variant="default">
            Join Meeting
          </Button>
        ) : (
          <Button className="w-full" variant="outline">
            View Minutes
          </Button>
        )}
      </CardFooter>
    </Card>
  );
}
