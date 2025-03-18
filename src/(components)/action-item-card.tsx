import React from "react";
import {
  CalendarIcon,
  CheckIcon,
  ClockIcon,
  AlertCircleIcon,
  UserIcon,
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
import { Checkbox } from "@/components/ui/checkbox";
import { Progress } from "@/components/ui/progress";

interface ActionItem {
  id: string;
  title: string;
  description: string;
  dueDate: string;
  status: string;
  priority: string;
  assignedTo: string;
  meetingId: string;
  meetingTitle: string;
  progress: number;
}

interface ActionItemCardProps {
  actionItem: ActionItem;
}

export function ActionItemCard({ actionItem }: ActionItemCardProps) {
  const [isCompleted, setIsCompleted] = React.useState(
    actionItem.status === "completed",
  );

  // Format date
  const formatDate = (dateString: string) => {
    const options: Intl.DateTimeFormatOptions = {
      month: "short",
      day: "numeric",
      year: "numeric",
    };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };

  // Get days remaining
  const getDaysRemaining = (dueDate: string) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const due = new Date(dueDate);
    due.setHours(0, 0, 0, 0);

    const diffTime = due.getTime() - today.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    return diffDays;
  };

  // Get priority badge
  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case "high":
        return (
          <Badge
            className="bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300"
          >
            <AlertCircleIcon className="h-3 w-3 mr-1" />
            High
          </Badge>
        );

      case "medium":
        return (
          <Badge
            className="bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-300"
          >
            Medium
          </Badge>
        );

      case "low":
        return (
          <Badge
            className="bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300"
          >
            Low
          </Badge>
        );

      default:
        return <Badge>{priority}</Badge>;
    }
  };

  // Handle checkbox change
  const handleCheckboxChange = () => {
    setIsCompleted(!isCompleted);
  };

  const daysRemaining = getDaysRemaining(actionItem.dueDate);
  const isOverdue = daysRemaining < 0;

  return (
    <Card
      className={`
 overflow-hidden transition-all hover:shadow-md
 ${isOverdue && !isCompleted ? "border-red-300 dark:border-red-700" : ""}
 `}
    >
      <CardHeader className="pb-2">
        <div className="flex justify-between items-start">
          <div className="flex items-start gap-2">
            <Checkbox
              id={`action-${actionItem.id}`}
              checked={isCompleted}
              onCheckedChange={handleCheckboxChange}
              className="mt-1"
            />

            <div>
              <CardTitle
                className={`text-lg font-bold ${isCompleted ? "line-through text-gray-400 dark:text-gray-500" : ""}`}
              >
                {actionItem.title}
              </CardTitle>
              <div
                className="text-xs text-gray-500 dark:text-gray-400 mt-1"
              >
                From: {actionItem.meetingTitle}
              </div>
            </div>
          </div>
          {getPriorityBadge(actionItem.priority)}
        </div>
      </CardHeader>

      <CardContent className="pb-2">
        <p
          className={`text-sm text-gray-500 dark:text-gray-400 line-clamp-2 mb-3 ${isCompleted ? "line-through opacity-70" : ""}`}
        >
          {actionItem.description}
        </p>

        <div className="space-y-2">
          <div
            className="flex items-center justify-between text-sm"
          >
            <div className="flex items-center">
              <CalendarIcon
                className="h-4 w-4 mr-2 text-gray-500 dark:text-gray-400"
              />
              <span>Due: {formatDate(actionItem.dueDate)}</span>
            </div>

            {!isCompleted && (
              <span
                className={`text-xs font-medium ${isOverdue ? "text-red-600 dark:text-red-400" : "text-gray-500 dark:text-gray-400"}`}
              >
                {isOverdue
                  ? `${Math.abs(daysRemaining)} day${Math.abs(daysRemaining) !== 1 ? "s" : ""} overdue`
                  : `${daysRemaining} day${daysRemaining !== 1 ? "s" : ""} left`}
              </span>
            )}
          </div>

          <div className="flex items-center text-sm">
            <UserIcon
              className="h-4 w-4 mr-2 text-gray-500 dark:text-gray-400"
            />
            <span>
              Assigned to:{" "}
              {actionItem.assignedTo === "me" ? "You" : actionItem.assignedTo}
            </span>
          </div>

          <div className="space-y-1">
            <div
              className="flex items-center justify-between text-xs"
            >
              <span>Progress</span>
              <span>{actionItem.progress}%</span>
            </div>
            <Progress value={actionItem.progress} className="h-2" />
          </div>
        </div>
      </CardContent>

      <CardFooter className="pt-2">
        <Button
          className="w-full"
          variant={isCompleted ? "outline" : "default"}
        >
          {isCompleted ? (
            <>
              <CheckIcon className="h-4 w-4 mr-2" />
              Completed
            </>
          ) : (
            "Update Progress"
          )}
        </Button>
      </CardFooter>
    </Card>
  );
}
