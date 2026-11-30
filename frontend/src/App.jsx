import "@/App.css";
import { useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";
import Navbar from "@/components/Navbar";
import Login from "@/pages/Login";
import Dashboard from "@/pages/Dashboard";
import ApplicationDetail from "@/pages/ApplicationDetail";
import Chat from "@/pages/Chat";
import { Toaster } from "sonner";

const SESSION_KEY = "oceanrag_admin_session";
const THEME_KEY = "oceanrag_admin_theme";

const getStoredTheme = () => {
  try {
    return localStorage.getItem(THEME_KEY) === "light" ? "light" : "dark";
  } catch (error) {
    console.warn("Could not read the saved admin theme preference.", error);
    return "dark";
  }
};

const isAuthenticated = () => {
  return !!localStorage.getItem(SESSION_KEY);
};

// Route guard: redirects to /login if no admin session exists
function ProtectedRoute({ children }) {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  return children;
}

function AppContent({ theme, onThemeChange }) {
  const navigate = useNavigate();
  const location = useLocation();
  const isLoginPage = location.pathname === "/login";
  const hasAdminSession = isAuthenticated();
  const activeTheme = hasAdminSession && !isLoginPage ? theme : "dark";

  const handleLoginSuccess = () => {
    navigate("/admin/applications");
  };

  const handleLogout = () => {
    localStorage.removeItem(SESSION_KEY);
    navigate("/login");
  };

  return (
    <div className="admin-theme-root" data-admin-theme={activeTheme}>
      <Toaster
        richColors
        closeButton
        theme={activeTheme}
        position="top-right"
        offset={{ top: 88, right: 24 }}
        mobileOffset={{ top: 76, right: 12 }}
      />
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>
      <Navbar
        onLogout={handleLogout}
        theme={activeTheme}
        onToggleTheme={onThemeChange}
      />
      <Routes>
        <Route path="/login" element={<Login onLoginSuccess={handleLoginSuccess} />} />
        {/* Admin routes (canonical) - protected */}
        <Route
          path="/admin/applications"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/applications/:id"
          element={
            <ProtectedRoute>
              <ApplicationDetail />
            </ProtectedRoute>
          }
        />
        {/* Legacy aliases */}
        <Route path="/" element={<Navigate to="/admin/applications" replace />} />
        <Route path="/dashboard" element={<Navigate to="/admin/applications" replace />} />
        <Route path="/dashboard/:id" element={<Navigate to={`/admin/applications/${window.location.pathname.split("/")[2]}`} replace />} />
        {/* Chat */}
        <Route
          path="/chat"
          element={
            <ProtectedRoute>
              <Chat />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/admin/applications" replace />} />
      </Routes>
    </div>
  );
}

function App() {
  const [theme, setTheme] = useState(getStoredTheme);
  const handleThemeChange = () => {
    const nextTheme = theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
    try {
      localStorage.setItem(THEME_KEY, nextTheme);
    } catch (error) {
      console.warn("Could not persist the admin theme preference.", error);
    }
  };

  return (
    <div className="App">
      <BrowserRouter>
        <AppContent theme={theme} onThemeChange={handleThemeChange} />
      </BrowserRouter>
    </div>
  );
}

export default App;