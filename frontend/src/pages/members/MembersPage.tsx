import React, { useState } from 'react';
import { Copy, Check, Crown, UserMinus, RefreshCw } from 'lucide-react';
import { MainLayout } from '../../layouts/MainLayout';
import { Card } from '../../components/common/Card';
import { Button } from '../../components/common/Button';
import { Avatar } from '../../components/common/Avatar';
import { Badge } from '../../components/common/Badge';
import { useHousehold } from '../../contexts/HouseholdContext';
import { useAuth } from '../../contexts/AuthContext';
import { useMembers, useUpdateMemberRole, useRemoveMember, useRegenerateInviteCode } from '../../hooks/useMembers';
import { cn } from '../../utils/cn';

export default function MembersPage() {
  const { user } = useAuth();
  const { currentHousehold, isAdmin } = useHousehold();
  const { data: members = [], isLoading } = useMembers();
  const updateRole = useUpdateMemberRole();
  const removeMember = useRemoveMember();
  const regenerateCode = useRegenerateInviteCode();

  const [copiedCode, setCopiedCode] = useState(false);

  const handleCopyCode = async () => {
    if (currentHousehold) {
      await navigator.clipboard.writeText(currentHousehold.invite_code);
      setCopiedCode(true);
      setTimeout(() => setCopiedCode(false), 2000);
    }
  };

  const handleRegenerateCode = () => {
    if (confirm('Generate a new invite code? The old code will no longer work.')) {
      regenerateCode.mutate();
    }
  };

  const handleToggleAdmin = (memberId: string, currentRole: string) => {
    const newRole = currentRole === 'admin' ? 'member' : 'admin';
    if (confirm(`Make this member ${newRole === 'admin' ? 'an admin' : 'a regular member'}?`)) {
      updateRole.mutate({ memberId, role: newRole });
    }
  };

  const handleRemoveMember = (memberId: string, memberName: string) => {
    if (confirm(`Remove ${memberName} from the household?`)) {
      removeMember.mutate(memberId);
    }
  };

  if (!currentHousehold) {
    return (
      <MainLayout>
        <div className="text-center py-12">
          <p className="text-chalk-gray">No household selected</p>
        </div>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <div className="space-y-6">
        {/* Header */}
        <h1 className="text-2xl font-display font-bold text-chalk-charcoal">Members</h1>

        {/* Invite Code Section */}
        <Card className="bg-chalk-sage/10 border border-chalk-sage/20">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="font-semibold text-chalk-charcoal mb-1">Invite Code</h3>
              <p className="text-sm text-chalk-gray">Share this code to invite new members</p>
            </div>
            <div className="flex items-center gap-2">
              <div className="px-4 py-2 bg-white rounded-xl font-mono text-lg tracking-widest text-chalk-charcoal">
                {currentHousehold.invite_code}
              </div>
              <Button variant="ghost" size="sm" onClick={handleCopyCode}>
                {copiedCode ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              </Button>
              {isAdmin && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleRegenerateCode}
                  isLoading={regenerateCode.isPending}
                >
                  <RefreshCw className="w-4 h-4" />
                </Button>
              )}
            </div>
          </div>
        </Card>

        {/* Members List */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="w-8 h-8 border-4 border-chalk-sage border-t-transparent rounded-full animate-spin mx-auto" />
          </div>
        ) : (
          <div className="space-y-3">
            {members.map((member) => {
              const isCurrentUser = member.user_id === user?.id;
              const isMemberAdmin = member.role === 'admin';

              return (
                <Card key={member.id} className="flex items-center gap-4">
                  <Avatar
                    src={member.avatar_url}
                    name={member.display_name || 'Unknown'}
                    size="lg"
                  />

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-chalk-charcoal truncate">
                        {member.display_name}
                        {isCurrentUser && (
                          <span className="text-chalk-gray font-normal"> (you)</span>
                        )}
                      </span>
                      {isMemberAdmin && (
                        <Crown className="w-4 h-4 text-yellow-500" />
                      )}
                    </div>
                    <div className="flex items-center gap-3 text-sm text-chalk-gray">
                      <span>{member.total_points} total pts</span>
                      <span>{member.weekly_points} this week</span>
                    </div>
                  </div>

                  <Badge variant={isMemberAdmin ? 'due-today' : 'default'} size="sm">
                    {isMemberAdmin ? 'Admin' : 'Member'}
                  </Badge>

                  {/* Admin actions */}
                  {isAdmin && !isCurrentUser && (
                    <div className="flex items-center gap-1">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleToggleAdmin(member.id, member.role)}
                        title={isMemberAdmin ? 'Remove admin' : 'Make admin'}
                      >
                        <Crown
                          className={cn(
                            'w-4 h-4',
                            isMemberAdmin ? 'text-yellow-500' : 'text-chalk-gray'
                          )}
                        />
                      </Button>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleRemoveMember(member.id, member.display_name || 'this member')}
                        title="Remove member"
                      >
                        <UserMinus className="w-4 h-4 text-status-overdue-dark" />
                      </Button>
                    </div>
                  )}
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </MainLayout>
  );
}
