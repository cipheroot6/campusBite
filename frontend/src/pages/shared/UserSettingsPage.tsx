import { useState } from 'react'
import { User, KeyRound, Save } from 'lucide-react'
import { useAuthStore } from '@/store/auth'
import { useMutation } from '@tanstack/react-query'
import api from '@/lib/api'
import { toast } from 'sonner'
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

export default function UserSettingsPage() {
  const { user, setUser } = useAuthStore()
  
  // Profile state
  const [name, setName] = useState(user?.name || '')
  const [department, setDepartment] = useState(user?.department || '')
  const [prevUser, setPrevUser] = useState(user)

  // Password state
  const [oldPassword, setOldPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  if (user !== prevUser) {
    setPrevUser(user)
    setName(user?.name || '')
    setDepartment(user?.department || '')
  }

  const updateProfile = useMutation({
    mutationFn: async () => {
      const { data } = await api.patch('/auth/me', { name, department: department || undefined })
      return data
    },
    onSuccess: (updatedUser) => {
      setUser(updatedUser)
      toast.success('Profile updated successfully')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || 'Failed to update profile')
    }
  })

  const changePassword = useMutation({
    mutationFn: async () => {
      if (newPassword !== confirmPassword) {
        throw new Error("New passwords do not match")
      }
      const { data } = await api.post('/auth/change-password', {
        old_password: oldPassword,
        new_password: newPassword
      })
      return data
    },
    onSuccess: () => {
      toast.success('Password changed successfully')
      setOldPassword('')
      setNewPassword('')
      setConfirmPassword('')
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || error.message || 'Failed to change password')
    }
  })

  return (
    <div className="space-y-6 max-w-4xl mx-auto px-4 sm:px-0">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Account Settings</h1>
        <p className="text-muted-foreground mt-1">Manage your profile and security preferences.</p>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <User className="w-5 h-5 text-primary" />
            <CardTitle>Profile Information</CardTitle>
          </div>
          <CardDescription>Update your personal details.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-6">
            <div className="space-y-2">
              <Label htmlFor="name">Full Name</Label>
              <Input 
                id="name" 
                value={name} 
                onChange={(e) => setName(e.target.value)} 
                disabled={updateProfile.isPending}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="email">Email (Cannot be changed)</Label>
              <Input 
                id="email" 
                value={user?.email || ''} 
                disabled 
                className="bg-muted/50 text-muted-foreground"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="department">Department</Label>
              <Input 
                id="department" 
                value={department} 
                onChange={(e) => setDepartment(e.target.value)} 
                disabled={updateProfile.isPending}
                placeholder="e.g. Computer Science"
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="studentId">Student ID</Label>
              <Input 
                id="studentId" 
                value={user?.student_id || 'N/A'} 
                disabled 
                className="bg-muted/50 text-muted-foreground"
              />
            </div>
          </div>
        </CardContent>
        <CardFooter className="bg-muted/20 border-t px-6 py-4 mt-6">
          <Button 
            onClick={() => updateProfile.mutate()} 
            disabled={updateProfile.isPending || !name} 
            className="w-full sm:w-auto flex items-center gap-2"
          >
            <Save className="w-4 h-4" />
            {updateProfile.isPending ? 'Saving...' : 'Save Profile'}
          </Button>
        </CardFooter>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <KeyRound className="w-5 h-5 text-primary" />
            <CardTitle>Change Password</CardTitle>
          </div>
          <CardDescription>Ensure your account is using a long, random password to stay secure.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="max-w-md space-y-4">
            <div className="space-y-2">
              <Label htmlFor="oldPassword">Current Password</Label>
              <Input 
                id="oldPassword" 
                type="password"
                value={oldPassword} 
                onChange={(e) => setOldPassword(e.target.value)} 
                disabled={changePassword.isPending}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="newPassword">New Password</Label>
              <Input 
                id="newPassword" 
                type="password"
                value={newPassword} 
                onChange={(e) => setNewPassword(e.target.value)} 
                disabled={changePassword.isPending}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="confirmPassword">Confirm New Password</Label>
              <Input 
                id="confirmPassword" 
                type="password"
                value={confirmPassword} 
                onChange={(e) => setConfirmPassword(e.target.value)} 
                disabled={changePassword.isPending}
              />
            </div>
          </div>
        </CardContent>
        <CardFooter className="bg-muted/20 border-t px-6 py-4 mt-6">
          <Button 
            onClick={() => changePassword.mutate()} 
            disabled={changePassword.isPending || !oldPassword || !newPassword || !confirmPassword} 
            className="w-full sm:w-auto flex items-center gap-2"
            variant="default"
          >
            <KeyRound className="w-4 h-4" />
            {changePassword.isPending ? 'Updating...' : 'Update Password'}
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
