import React, { useState } from "react";
import { SearchBar } from "(components)/search-bar";
import { MeetingCard } from "(components)/meeting-card";
import { ActionItemCard } from "(components)/action-item-card";
import { FloatingActionButton } from "(components)/floating-action-button";
import { mockMeetings, mockActionItems } from "(components)/mock-data";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { CalendarIcon, ClockIcon, CheckSquareIcon } from "lucide-react";

export default function Dashboard() {
  const [searchQuery, setSearchQuery] = useState("");

  // Filter meetings based on search query
  const filteredMeetings = mockMeetings.filter(
    (meeting) =>
      meeting.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      meeting.description.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  // Filter action items based on search query
  const filteredActionItems = mockActionItems.filter((item) =>
    item.title.toLowerCase().includes(searchQuery.toLowerCase()),
  );

  // Get upcoming meetings (scheduled in the future)
  const upcomingMeetings = filteredMeetings.filter(
    (meeting) => new Date(meeting.scheduledDate) > new Date(),
  );

  // Get recent meetings that need review
  const meetingsNeedingReview = filteredMeetings.filter(
    (meeting) => meeting.status === "needs-review",
  );

  // Get action items assigned to current user
  const myActionItems = filteredActionItems.filter(
    (item) => item.assignedTo === "me",
  );

  return (
    <div className="container mx-auto max-w-7xl">
      <div
        className="flex flex-col md:flex-row items-start md:items-center justify-between mb-6"
      >
        <div>
          <h1 className="text-2xl md:text-3xl font-bold">
            Meeting Minutes Pro
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Welcome back! You have {myActionItems.length} pending action items.
          </p>
        </div>
        <div className="mt-4 md:mt-0 w-full md:w-auto">
          <SearchBar
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            placeholder="Search meetings or action items..."
          />
        </div>
      </div>

      <Tabs defaultValue="upcoming" className="w-full mb-8">
        <TabsList className="mb-4">
          <TabsTrigger
            value="upcoming"
            className="flex items-center"
          >
            <CalendarIcon className="mr-2 h-4 w-4" />
            Upcoming Meetings
            <Badge
              className="ml-2 bg-blue-500 text-white dark:bg-blue-600"
            >
              {upcomingMeetings.length}
            </Badge>
          </TabsTrigger>
          <TabsTrigger value="review" className="flex items-center">
            <ClockIcon className="mr-2 h-4 w-4" />
            Needs Review
            <Badge
              className="ml-2 bg-amber-500 text-white dark:bg-amber-600"
            >
              {meetingsNeedingReview.length}
            </Badge>
          </TabsTrigger>
          <TabsTrigger
            value="actions"
            className="flex items-center"
          >
            <CheckSquareIcon className="mr-2 h-4 w-4" />
            My Action Items
            <Badge
              className="ml-2 bg-green-500 text-white dark:bg-green-600"
            >
              {myActionItems.length}
            </Badge>
          </TabsTrigger>
        </TabsList>

        <TabsContent value="upcoming" className="space-y-4">
          {upcomingMeetings.length > 0 ? (
            <div
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
            >
              {upcomingMeetings.map((meeting, index) => (
                <MeetingCard
                  key={meeting.id}
                  meeting={meeting}
                  id={`yibdf1_${index}`}
                />
              ))}
            </div>
          ) : (
            <div
              className="text-center py-12 bg-gray-100 dark:bg-gray-800 rounded-lg"
            >
              <p className="text-gray-500 dark:text-gray-400">
                No upcoming meetings found
              </p>
            </div>
          )}
        </TabsContent>

        <TabsContent value="review" className="space-y-4">
          {meetingsNeedingReview.length > 0 ? (
            <div
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
            >
              {meetingsNeedingReview.map((meeting, index) => (
                <MeetingCard
                  key={meeting.id}
                  meeting={meeting}
                  id={`iulcj3_${index}`}
                />
              ))}
            </div>
          ) : (
            <div
              className="text-center py-12 bg-gray-100 dark:bg-gray-800 rounded-lg"
            >
              <p className="text-gray-500 dark:text-gray-400">
                No meetings need review
              </p>
            </div>
          )}
        </TabsContent>

        <TabsContent value="actions" className="space-y-4">
          {myActionItems.length > 0 ? (
            <div
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
            >
              {myActionItems.map((item, index) => (
                <ActionItemCard
                  key={item.id}
                  actionItem={item}
                  id={`l8ga6z_${index}`}
                />
              ))}
            </div>
          ) : (
            <div
              className="text-center py-12 bg-gray-100 dark:bg-gray-800 rounded-lg"
            >
              <p className="text-gray-500 dark:text-gray-400">
                No action items assigned to you
              </p>
            </div>
          )}
        </TabsContent>
      </Tabs>

      <FloatingActionButton />
    </div>
  );
}
