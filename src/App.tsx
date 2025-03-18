import React, { useState } from "react";
import Layout from "pages/layout";
import Dashboard from "pages/dashboard";

export default function App() {
  const [currentPage, setCurrentPage] = useState("dashboard");

  // Simple conditional rendering instead of routing
  const renderPage = () => {
    switch (currentPage) {
      case "dashboard":
        return <Dashboard />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <Layout setCurrentPage={setCurrentPage}>
      {renderPage()}
    </Layout>
  );
}
