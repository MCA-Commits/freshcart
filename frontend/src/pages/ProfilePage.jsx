import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { integrationApi, setAuthToken } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function ProfilePage() {
  const { user, setUser, authLoading } = useAuth();
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [profileMsg, setProfileMsg] = useState({ type: '', text: '' });
  const [savingProfile, setSavingProfile] = useState(false);

  const [passwords, setPasswords] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });
  const [pwdMsg, setPwdMsg] = useState({ type: '', text: '' });
  const [savingPwd, setSavingPwd] = useState(false);

  useEffect(() => {
    if (user) {
      setName(user.name || '');
      setPhone(user.phone || '');
    }
  }, [user]);

  if (authLoading) {
    return <div className="container py-5 text-center text-muted">Loading profile...</div>;
  }

  if (!user) {
    return (
      <div className="container pb-5">
        <div className="alert alert-warning d-flex justify-content-between align-items-center">
          <span>Please log in to view and manage your profile.</span>
          <Link to="/login" state={{ from: '/profile' }} className="btn btn-sm btn-success">
            Login
          </Link>
        </div>
      </div>
    );
  }

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setProfileMsg({ type: '', text: '' });
    if (name.trim().length < 2) {
      setProfileMsg({ type: 'danger', text: 'Full name must be at least 2 characters long.' });
      return;
    }
    const cleanPhone = phone.replace(/\s+/g, '').trim();
    if (cleanPhone && !/^[0-9]{10}$/.test(cleanPhone)) {
      setProfileMsg({ type: 'danger', text: 'Mobile number must be a valid 10-digit number.' });
      return;
    }

    setSavingProfile(true);
    try {
      const res = await integrationApi.updateProfile({ name: name.trim(), phone: cleanPhone });
      setUser(res.user);
      setProfileMsg({ type: 'success', text: 'Profile updated successfully.' });
    } catch (err) {
      setProfileMsg({ type: 'danger', text: err.message });
    } finally {
      setSavingProfile(false);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setPwdMsg({ type: '', text: '' });
    if (passwords.newPassword !== passwords.confirmPassword) {
      setPwdMsg({ type: 'danger', text: 'New password and confirmation do not match.' });
      return;
    }

    setSavingPwd(true);
    try {
      const res = await integrationApi.changePassword(
        passwords.currentPassword,
        passwords.newPassword
      );
      if (res.token) setAuthToken(res.token);
      if (res.user) setUser(res.user);
      setPasswords({ currentPassword: '', newPassword: '', confirmPassword: '' });
      setPwdMsg({
        type: 'success',
        text: 'Password updated. Other active sessions have been signed out.'
      });
    } catch (err) {
      setPwdMsg({ type: 'danger', text: err.message });
    } finally {
      setSavingPwd(false);
    }
  };

  return (
    <div className="container pb-5">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2 className="mb-0">My Profile</h2>
        <div className="d-flex gap-2">
          <Link to="/addresses" className="btn btn-outline-success btn-sm">
            Saved Addresses
          </Link>
          <Link to="/orders" className="btn btn-outline-secondary btn-sm">
            My Orders
          </Link>
        </div>
      </div>

      <div className="row g-4">
        <div className="col-lg-6">
          <div className="card shadow-sm h-100">
            <div className="card-body">
              <h5 className="card-title mb-3">Account Details</h5>
              {profileMsg.text && (
                <div className={`alert alert-${profileMsg.type} py-2 small`}>
                  {profileMsg.text}
                </div>
              )}
              <form onSubmit={handleProfileSave}>
                <div className="mb-3">
                  <label className="form-label">Email Address</label>
                  <input type="email" className="form-control" value={user.email} disabled />
                </div>
                <div className="mb-3">
                  <label className="form-label">Full Name *</label>
                  <input
                    type="text"
                    className="form-control"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>
                <div className="mb-3">
                  <label className="form-label">Mobile Number (10 digits)</label>
                  <input
                    type="tel"
                    inputMode="numeric"
                    maxLength={10}
                    className="form-control"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </div>
                <p className="text-muted small">
                  Role: <strong className="text-capitalize">{user.role}</strong>
                  {user.createdAt && (
                    <> · Member since {new Date(user.createdAt).toLocaleDateString('en-IN')}</>
                  )}
                </p>
                <button type="submit" className="btn btn-success" disabled={savingProfile}>
                  {savingProfile ? 'Saving...' : 'Save Changes'}
                </button>
              </form>
            </div>
          </div>
        </div>

        <div className="col-lg-6">
          <div className="card shadow-sm h-100">
            <div className="card-body">
              <h5 className="card-title mb-3">Change Password</h5>
              {pwdMsg.text && (
                <div className={`alert alert-${pwdMsg.type} py-2 small`}>{pwdMsg.text}</div>
              )}
              <form onSubmit={handlePasswordChange}>
                <div className="mb-3">
                  <label className="form-label">Current Password *</label>
                  <input
                    type="password"
                    className="form-control"
                    value={passwords.currentPassword}
                    onChange={(e) =>
                      setPasswords({ ...passwords, currentPassword: e.target.value })
                    }
                    required
                  />
                </div>
                <div className="mb-3">
                  <label className="form-label">New Password *</label>
                  <input
                    type="password"
                    className="form-control"
                    minLength={8}
                    value={passwords.newPassword}
                    onChange={(e) => setPasswords({ ...passwords, newPassword: e.target.value })}
                    required
                  />
                  <div className="form-text">
                    Min 8 chars with uppercase, lowercase, and a number or symbol.
                  </div>
                </div>
                <div className="mb-3">
                  <label className="form-label">Confirm New Password *</label>
                  <input
                    type="password"
                    className="form-control"
                    value={passwords.confirmPassword}
                    onChange={(e) =>
                      setPasswords({ ...passwords, confirmPassword: e.target.value })
                    }
                    required
                  />
                </div>
                <button type="submit" className="btn btn-outline-success" disabled={savingPwd}>
                  {savingPwd ? 'Updating...' : 'Update Password'}
                </button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
