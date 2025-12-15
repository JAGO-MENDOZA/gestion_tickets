"""
Django management command to generate fake data for performance testing.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import random

from ticket_support.tickets.models import Ticket, Comment, TicketStatus, TicketPriority

User = get_user_model()


class Command(BaseCommand):
    help = "Generate fake tickets and comments for performance testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--tickets",
            type=int,
            default=10000,
            help="Number of tickets to generate (default: 10000)",
        )
        parser.add_argument(
            "--comments-per-ticket",
            type=int,
            default=5,
            help="Average number of comments per ticket (default: 5)",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=1000,
            help="Batch size for bulk operations (default: 1000)",
        )

    def handle(self, *args, **options):
        tickets_count = options["tickets"]
        comments_per_ticket = options["comments_per_ticket"]
        batch_size = options["batch_size"]

        self.stdout.write(
            self.style.SUCCESS(
                f"Starting generation of {tickets_count} tickets with ~{comments_per_ticket} comments each..."
            )
        )

        # Get or create users
        customers = list(User.objects.filter(role="customer"))
        agents = list(User.objects.filter(role="agent"))

        if not customers:
            self.stdout.write(self.style.WARNING("No customers found. Creating test customers..."))
            customers = self._create_test_users("customer", 100)

        if not agents:
            self.stdout.write(self.style.WARNING("No agents found. Creating test agents..."))
            agents = self._create_test_users("agent", 10)

        # Generate tickets in batches
        total_comments = 0
        with transaction.atomic():
            # Disable signals for better performance
            from django.db.models.signals import post_save
            from ticket_support.tickets.models import Ticket, Comment

            # Generate tickets
            tickets = []
            for i in range(tickets_count):
                ticket = Ticket(
                    title=f"Test Ticket {i+1}: {self._random_title()}",
                    description=self._random_description(),
                    status=random.choice(list(TicketStatus.values)),
                    priority=random.choice(list(TicketPriority.values)),
                    created_by=random.choice(customers),
                    assigned_to=random.choice(agents) if random.random() > 0.3 else None,
                    created_at=timezone.now() - timedelta(days=random.randint(0, 365)),
                )
                tickets.append(ticket)

                # Bulk create in batches
                if len(tickets) >= batch_size:
                    Ticket.objects.bulk_create(tickets, ignore_conflicts=True)
                    self.stdout.write(f"Created {len(tickets)} tickets...")
                    tickets = []

            # Create remaining tickets
            if tickets:
                Ticket.objects.bulk_create(tickets, ignore_conflicts=True)
                self.stdout.write(f"Created {len(tickets)} tickets...")

            # Generate comments
            all_tickets = list(Ticket.objects.all())
            comments = []
            comments_count = 0

            for ticket in all_tickets:
                num_comments = random.randint(1, comments_per_ticket * 2)
                ticket_users = [ticket.created_by] + (
                    [ticket.assigned_to] if ticket.assigned_to else []
                ) + random.sample(customers + agents, min(3, len(customers + agents)))

                for j in range(num_comments):
                    comment = Comment(
                        ticket=ticket,
                        content=self._random_comment(),
                        created_by=random.choice(ticket_users),
                        created_at=ticket.created_at
                        + timedelta(hours=random.randint(1, 720)),
                    )
                    comments.append(comment)
                    comments_count += 1

                    # Bulk create in batches
                    if len(comments) >= batch_size:
                        Comment.objects.bulk_create(comments, ignore_conflicts=True)
                        self.stdout.write(f"Created {len(comments)} comments...")
                        total_comments += len(comments)
                        comments = []

            # Create remaining comments
            if comments:
                Comment.objects.bulk_create(comments, ignore_conflicts=True)
                total_comments += len(comments)
                self.stdout.write(f"Created {len(comments)} comments...")

        self.stdout.write(
            self.style.SUCCESS(
                f"\nSuccessfully generated:\n"
                f"  - {tickets_count} tickets\n"
                f"  - {total_comments} comments\n"
                f"  - {len(customers)} customers\n"
                f"  - {len(agents)} agents"
            )
        )

    def _create_test_users(self, role, count):
        """Create test users."""
        users = []
        for i in range(count):
            user = User(
                username=f"test_{role}_{i}",
                email=f"test_{role}_{i}@example.com",
                role=role,
                first_name=f"Test {role.title()}",
                last_name=str(i),
            )
            users.append(user)

        User.objects.bulk_create(users, ignore_conflicts=True)
        return list(User.objects.filter(role=role))

    def _random_title(self):
        """Generate random ticket title."""
        titles = [
            "Login issue",
            "Payment problem",
            "Feature request",
            "Bug report",
            "Account access",
            "Billing question",
            "Technical support",
            "Product inquiry",
            "Service complaint",
            "General question",
        ]
        return random.choice(titles)

    def _random_description(self):
        """Generate random ticket description."""
        descriptions = [
            "I'm experiencing an issue with the system.",
            "Can you help me with this problem?",
            "I need assistance with a feature.",
            "There seems to be a bug in the application.",
            "I have a question about my account.",
            "I'm unable to complete a transaction.",
            "The system is not working as expected.",
            "I need help understanding how to use this feature.",
            "There's an error message appearing.",
            "I would like to request a new feature.",
        ]
        return random.choice(descriptions)

    def _random_comment(self):
        """Generate random comment."""
        comments = [
            "Thanks for reporting this issue.",
            "We're looking into this problem.",
            "Can you provide more details?",
            "This has been fixed in the latest update.",
            "We'll get back to you soon.",
            "Thank you for your patience.",
            "We're working on a solution.",
            "This is a known issue and we're addressing it.",
            "Please try the following steps...",
            "We've escalated this to our technical team.",
        ]
        return random.choice(comments)

