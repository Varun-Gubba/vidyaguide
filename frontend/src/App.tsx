import { Route, Routes, Navigate } from "react-router-dom";
import { SupabaseProvider } from "./supabase/SupabaseProvider";
import { AuthPage } from "./pages/AuthPage";
import { DashboardPage } from "./pages/DashboardPage";
import { ResumePage } from "./pages/ResumePage";
import { InterviewPage } from "./pages/InterviewPage";
import { LearningPage } from "./pages/LearningPage";
import { GamificationPage } from "./pages/GamificationPage";
import { useSession } from "./supabase/useSession";

const ProtectedRoute = ({ children }: { children: JSX.Element }) => {
  const { sessionLoading, session } = useSession();
  if (sessionLoading) return <div className="center">Loading...</div>;
  if (!session) return <Navigate to="/auth" replace />;
  return children;
};

function App() {
  return (
    <SupabaseProvider>
      <Routes>
        <Route path="/auth" element={<AuthPage />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/resume"
          element={
            <ProtectedRoute>
              <ResumePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/interview"
          element={
            <ProtectedRoute>
              <InterviewPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/learning"
          element={
            <ProtectedRoute>
              <LearningPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/gamification"
          element={
            <ProtectedRoute>
              <GamificationPage />
            </ProtectedRoute>
          }
        />
      </Routes>
    </SupabaseProvider>
  );
}

export default App;

