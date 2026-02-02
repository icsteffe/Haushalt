import React, { useState } from 'react';
import { SkipForward } from 'lucide-react';
import { Modal } from '../../common/Modal';
import { Button } from '../../common/Button';
import { Input } from '../../common/Input';

interface SkipButtonProps {
  onSkip: (password: string, reason?: string) => void;
  isOpen: boolean;
  onOpenChange: (open: boolean) => void;
}

export default function SkipButton({ onSkip, isOpen, onOpenChange }: SkipButtonProps) {
  const [password, setPassword] = useState('');
  const [reason, setReason] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!password.trim()) {
      setError('Password is required');
      return;
    }

    setIsLoading(true);
    try {
      await onSkip(password, reason || undefined);
      setPassword('');
      setReason('');
    } catch {
      setError('Invalid password');
    } finally {
      setIsLoading(false);
    }
  };

  const handleClose = () => {
    setPassword('');
    setReason('');
    setError('');
    onOpenChange(false);
  };

  return (
    <>
      {/* Skip button - grey transparent, lower right corner */}
      <button
        onClick={() => onOpenChange(true)}
        className="skip-button"
        aria-label="Skip this chore"
      >
        <SkipForward />
      </button>

      {/* Skip password modal */}
      <Modal isOpen={isOpen} onClose={handleClose} title="Skip Chore" size="sm">
        <form onSubmit={handleSubmit} className="space-y-4">
          <p className="text-sm text-chalk-gray">
            Enter the skip password to skip this chore. This action cannot be undone.
          </p>

          <Input
            type="password"
            label="Skip Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter skip password"
            error={error}
            autoFocus
          />

          <Input
            label="Reason (optional)"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            placeholder="Why are you skipping?"
          />

          <div className="flex gap-3 pt-2">
            <Button type="button" variant="ghost" onClick={handleClose} className="flex-1">
              Cancel
            </Button>
            <Button type="submit" variant="danger" isLoading={isLoading} className="flex-1">
              Skip Chore
            </Button>
          </div>
        </form>
      </Modal>
    </>
  );
}
