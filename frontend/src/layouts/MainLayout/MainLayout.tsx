import React, { ReactNode } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Home, ListTodo, Trophy, Users, Settings, LogOut, Menu } from 'lucide-react';
import { cn } from '../../utils/cn';
import { useAuth } from '../../contexts/AuthContext';
import { useHousehold } from '../../contexts/HouseholdContext';
import { Avatar } from '../../components/common/Avatar';

interface MainLayoutProps {
  children: ReactNode;
}

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: Home },
  { path: '/chores', label: 'Chores', icon: ListTodo },
  { path: '/leaderboard', label: 'Leaderboard', icon: Trophy },
  { path: '/members', label: 'Members', icon: Users },
];

export default function MainLayout({ children }: MainLayoutProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const { currentHousehold, households, selectHousehold, isAdmin } = useHousehold();
  const [showMobileMenu, setShowMobileMenu] = React.useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-chalk-white">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-white/80 backdrop-blur-md border-b border-chalk-gray/10">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          {/* Logo and household selector */}
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-chalk-sage flex items-center justify-center">
                <span className="text-white font-bold">H</span>
              </div>
              <span className="font-display font-bold text-xl text-chalk-charcoal hidden sm:block">
                Haushalt
              </span>
            </Link>

            {/* Household selector */}
            {households.length > 1 && (
              <select
                value={currentHousehold?.id || ''}
                onChange={(e) => {
                  const h = households.find((h) => h.id === e.target.value);
                  if (h) selectHousehold(h);
                }}
                className="px-3 py-1.5 rounded-lg bg-chalk-cream border border-chalk-gray/20 text-sm"
              >
                {households.map((h) => (
                  <option key={h.id} value={h.id}>
                    {h.name}
                  </option>
                ))}
              </select>
            )}
          </div>

          {/* Desktop nav */}
          <nav className="hidden md:flex items-center gap-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={cn(
                    'px-4 py-2 rounded-xl flex items-center gap-2 transition-colors',
                    isActive
                      ? 'bg-chalk-sage text-white'
                      : 'text-chalk-gray hover:bg-chalk-cream hover:text-chalk-charcoal'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  <span className="text-sm font-medium">{item.label}</span>
                </Link>
              );
            })}
            {isAdmin && (
              <Link
                to="/settings"
                className={cn(
                  'px-4 py-2 rounded-xl flex items-center gap-2 transition-colors',
                  location.pathname === '/settings'
                    ? 'bg-chalk-sage text-white'
                    : 'text-chalk-gray hover:bg-chalk-cream hover:text-chalk-charcoal'
                )}
              >
                <Settings className="w-4 h-4" />
                <span className="text-sm font-medium">Settings</span>
              </Link>
            )}
          </nav>

          {/* User menu */}
          <div className="flex items-center gap-3">
            {user && (
              <div className="hidden sm:flex items-center gap-2">
                <Avatar src={user.avatar_url} name={user.display_name} size="sm" />
                <span className="text-sm font-medium text-chalk-charcoal">
                  {user.display_name}
                </span>
              </div>
            )}
            <button
              onClick={handleLogout}
              className="p-2 rounded-lg hover:bg-chalk-cream transition-colors"
              title="Logout"
            >
              <LogOut className="w-5 h-5 text-chalk-gray" />
            </button>
            <button
              onClick={() => setShowMobileMenu(!showMobileMenu)}
              className="p-2 rounded-lg hover:bg-chalk-cream transition-colors md:hidden"
            >
              <Menu className="w-5 h-5 text-chalk-charcoal" />
            </button>
          </div>
        </div>

        {/* Mobile menu */}
        {showMobileMenu && (
          <nav className="md:hidden border-t border-chalk-gray/10 bg-white p-4 space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setShowMobileMenu(false)}
                  className={cn(
                    'px-4 py-3 rounded-xl flex items-center gap-3 transition-colors',
                    isActive
                      ? 'bg-chalk-sage text-white'
                      : 'text-chalk-gray hover:bg-chalk-cream'
                  )}
                >
                  <Icon className="w-5 h-5" />
                  <span className="font-medium">{item.label}</span>
                </Link>
              );
            })}
            {isAdmin && (
              <Link
                to="/settings"
                onClick={() => setShowMobileMenu(false)}
                className={cn(
                  'px-4 py-3 rounded-xl flex items-center gap-3 transition-colors',
                  location.pathname === '/settings'
                    ? 'bg-chalk-sage text-white'
                    : 'text-chalk-gray hover:bg-chalk-cream'
                )}
              >
                <Settings className="w-5 h-5" />
                <span className="font-medium">Settings</span>
              </Link>
            )}
          </nav>
        )}
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-4 py-6">{children}</main>

      {/* Mobile bottom nav */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-chalk-gray/10 z-40">
        <div className="flex items-center justify-around h-16">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  'flex flex-col items-center gap-1 px-4 py-2 transition-colors',
                  isActive ? 'text-chalk-sage' : 'text-chalk-gray'
                )}
              >
                <Icon className="w-5 h-5" />
                <span className="text-xs">{item.label}</span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
