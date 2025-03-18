import React from "react";

// Mock meetings data
export const mockMeetings = [
  {
    id: "1",
    title: "Board Meeting",
    description:
      "Monthly board meeting to discuss budget and upcoming events. We will review the financial reports and plan for the next quarter.",
    scheduledDate: "2023-11-15T14:00:00",
    duration: 90,
    attendees: 8,
    status: "needs-review",
    type: "board",
  },
  {
    id: "2",
    title: "Fundraising Committee",
    description:
      "Planning session for the annual fundraiser. We need to finalize the venue, catering, and entertainment options.",
    scheduledDate: "2023-11-20T10:00:00",
    duration: 60,
    attendees: 5,
    status: "upcoming",
    type: "committee",
  },
  {
    id: "3",
    title: "General Assembly",
    description:
      "Annual general assembly for all members. Election of new board members and presentation of annual report.",
    scheduledDate: "2023-12-05T18:00:00",
    duration: 120,
    attendees: 25,
    status: "upcoming",
    type: "general",
  },
  {
    id: "4",
    title: "Budget Review",
    description:
      "Quarterly budget review meeting. We will analyze expenses and make adjustments for the next quarter.",
    scheduledDate: new Date(
      new Date().getTime() - 7 * 24 * 60 * 60 * 1000,
    ).toISOString(), // 7 days ago
    duration: 75,
    attendees: 6,
    status: "completed",
    type: "board",
  },
  {
    id: "5",
    title: "Event Planning",
    description:
      "Planning for the community summer event. Discussion of logistics, volunteers, and activities.",
    scheduledDate: new Date(
      new Date().getTime() + 14 * 24 * 60 * 60 * 1000,
    ).toISOString(), // 14 days in future
    duration: 60,
    attendees: 7,
    status: "upcoming",
    type: "committee",
  },
  {
    id: "6",
    title: "Emergency Meeting",
    description:
      "Emergency meeting to discuss urgent facility repairs needed after recent storm damage.",
    scheduledDate: new Date().toISOString(), // Now (for "happening now" state)
    duration: 45,
    attendees: 10,
    status: "upcoming",
    type: "board",
  },
  {
    id: "7",
    title: "Volunteer Coordination",
    description:
      "Monthly meeting to coordinate volunteer schedules and discuss upcoming needs.",
    scheduledDate: new Date(
      new Date().getTime() - 2 * 24 * 60 * 60 * 1000,
    ).toISOString(), // 2 days ago
    duration: 60,
    attendees: 12,
    status: "needs-review",
    type: "committee",
  },
];

// Mock action items data
export const mockActionItems = [
  {
    id: "1",
    title: "Prepare financial report",
    description:
      "Create a detailed financial report for the last quarter to present at the next board meeting.",
    dueDate: "2023-11-10",
    status: "in-progress",
    priority: "high",
    assignedTo: "me",
    meetingId: "1",
    meetingTitle: "Board Meeting",
    progress: 75,
  },
  {
    id: "2",
    title: "Contact venue options",
    description:
      "Reach out to potential venues for the annual fundraiser and get quotes.",
    dueDate: "2023-11-15",
    status: "not-started",
    priority: "medium",
    assignedTo: "me",
    meetingId: "2",
    meetingTitle: "Fundraising Committee",
    progress: 0,
  },
  {
    id: "3",
    title: "Draft election procedures",
    description:
      "Create a document outlining the election procedures for the upcoming general assembly.",
    dueDate: "2023-11-25",
    status: "in-progress",
    priority: "medium",
    assignedTo: "me",
    meetingId: "3",
    meetingTitle: "General Assembly",
    progress: 30,
  },
  {
    id: "4",
    title: "Update budget spreadsheet",
    description:
      "Update the budget spreadsheet with the latest expenses and income.",
    dueDate: new Date(new Date().getTime() - 3 * 24 * 60 * 60 * 1000)
      .toISOString()
      .split("T")[0], // 3 days ago
    status: "completed",
    priority: "high",
    assignedTo: "me",
    meetingId: "4",
    meetingTitle: "Budget Review",
    progress: 100,
  },
  {
    id: "5",
    title: "Create volunteer sign-up form",
    description:
      "Create an online form for volunteers to sign up for the summer event.",
    dueDate: "2023-11-30",
    status: "in-progress",
    priority: "low",
    assignedTo: "Sarah Johnson",
    meetingId: "5",
    meetingTitle: "Event Planning",
    progress: 50,
  },
  {
    id: "6",
    title: "Get repair quotes",
    description:
      "Contact contractors for quotes on the facility repairs needed after the storm.",
    dueDate: new Date(new Date().getTime() + 1 * 24 * 60 * 60 * 1000)
      .toISOString()
      .split("T")[0], // 1 day in future
    status: "in-progress",
    priority: "high",
    assignedTo: "me",
    meetingId: "6",
    meetingTitle: "Emergency Meeting",
    progress: 25,
  },
  {
    id: "7",
    title: "Update volunteer handbook",
    description:
      "Update the volunteer handbook with new procedures and guidelines.",
    dueDate: "2023-12-15",
    status: "not-started",
    priority: "low",
    assignedTo: "me",
    meetingId: "7",
    meetingTitle: "Volunteer Coordination",
    progress: 0,
  },
];

// This is a component that doesn't render anything but exports the mock data
export default function MockData() {
  return null;
}
