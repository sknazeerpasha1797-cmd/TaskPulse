import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taskpulse.settings')
django.setup()

from django.test import Client, override_settings
from django.contrib.auth import get_user_model
from django.core import mail
from projects.models import Project, ProjectMember, ProjectInvite

User = get_user_model()

def test_full_email_invite_flow():
    print("--- STARTING TEST FLOW ---")
    
    # Use locmem backend for testing email capture in memory
    with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
        from django.core import mail
        mail.outbox = []
        
        # 1. Register User A
        client_a = Client()
        reg_response_a = client_a.post('/accounts/register/', {
            'username': 'usera_test',
            'email': 'usera_test@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        assert reg_response_a.status_code == 302, f"User A registration failed: {reg_response_a.status_code}"
        user_a = User.objects.get(username='usera_test')
        assert user_a.email == 'usera_test@example.com', "User A email mismatch"
        print("1. User A registered successfully:", user_a.email)

        # 2. User A creates a project
        project = Project.objects.create(
            name='Secret Launch Project',
            owner=user_a
        )
        ProjectMember.objects.create(project=project, user=user_a, role='OWNER')
        print(f"2. Project created: '{project.name}' (slug: {project.slug})")

        # 3 & 4 & 5 & 6. User A sends invite to User B's email
        invite_email = 'userb_test@example.com'
        invite_role = 'ADMIN'
        
        invite_response = client_a.post(f'/projects/{project.slug}/members/', {
            'action': 'invite',
            'email': invite_email,
            'role': invite_role,
        })
        assert invite_response.status_code == 302, f"Invite POST failed: {invite_response.status_code}"
        print(f"3-6. Sent invite to {invite_email} with role {invite_role}")

        # 7. Confirm backend created ProjectInvite record
        invite_rec = ProjectInvite.objects.filter(project=project, email=invite_email).first()
        assert invite_rec is not None, "ProjectInvite record not created in DB!"
        assert invite_rec.role == invite_role, "ProjectInvite role mismatch!"
        print(f"7. ProjectInvite DB record confirmed. Token: {invite_rec.token}")

        # 8 & 9. Confirm email in mail.outbox
        assert len(mail.outbox) == 1, f"Expected 1 email sent, found {len(mail.outbox)}"
        sent_email = mail.outbox[0]
        assert sent_email.to == [invite_email], f"Email recipient mismatch: {sent_email.to}"
        assert project.name in sent_email.subject, "Project name missing from email subject"
        assert str(invite_rec.token) in sent_email.body or str(invite_rec.token) in sent_email.alternatives[0][0], "Invite token missing from email body!"
        print(f"8-9. Email captured in outbox successfully. Subject: '{sent_email.subject}'")

        # 10. User B registers an account
        client_b = Client()
        reg_response_b = client_b.post('/accounts/register/', {
            'username': 'userb_test',
            'email': invite_email,
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        assert reg_response_b.status_code == 302, f"User B registration failed: {reg_response_b.status_code}"
        user_b = User.objects.get(username='userb_test')
        print("10. User B registered successfully with email:", user_b.email)

        # 11. User B opens invitation link and accepts
        invite_url = f'/projects/invites/{invite_rec.token}/'
        
        # GET confirmation page
        get_invite_resp = client_b.get(invite_url)
        assert get_invite_resp.status_code == 200, f"Accept invite GET failed: {get_invite_resp.status_code}"
        
        # POST to accept
        post_accept_resp = client_b.post(invite_url)
        assert post_accept_resp.status_code == 302, f"Accept invite POST failed: {post_accept_resp.status_code}"
        print("11. User B accepted the invitation.")

        # 12. Confirm User B appears in Active Members with correct role
        b_membership = ProjectMember.objects.filter(project=project, user=user_b).first()
        assert b_membership is not None, "User B is not in ProjectMember!"
        assert b_membership.role == invite_role, f"User B role expected {invite_role}, got {b_membership.role}"
        
        # Confirm ProjectInvite is cleaned up
        assert not ProjectInvite.objects.filter(id=invite_rec.id).exists(), "ProjectInvite record was not deleted after acceptance!"
        
        print("12. Confirmed User B is now Active Member of project with role:", b_membership.role)

        # Clean up test users & project
        project.delete()
        user_a.delete()
        user_b.delete()
        
        print("--- FULL FLOW VERIFICATION SUCCESSFUL ---")

if __name__ == '__main__':
    test_full_email_invite_flow()
