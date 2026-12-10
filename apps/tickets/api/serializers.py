from rest_framework import serializers

from apps.accounts.models import User
from apps.tickets.models import Attachment, Category, Comment, Ticket


class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "role"]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class CommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "content", "author", "created_at"]
        read_only_fields = ["id", "author", "created_at"]


class AttachmentSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="file.name", read_only=True)
    url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ["id", "name", "url", "created_at"]
        read_only_fields = fields

    def get_url(self, attachment):
        request = self.context.get("request")
        if not attachment.file:
            return None
        url = attachment.file.url
        return request.build_absolute_uri(url) if request else url


class TicketSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category",
        queryset=Category.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    created_by = UserSummarySerializer(read_only=True)
    assignee = UserSummarySerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee",
        queryset=User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.MANAGER]
        ),
        required=False,
        allow_null=True,
        write_only=True,
    )
    comments = CommentSerializer(many=True, read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "category",
            "category_id",
            "created_by",
            "assignee",
            "assignee_id",
            "created_at",
            "updated_at",
            "comments",
            "attachments",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "created_at",
            "updated_at",
            "comments",
            "attachments",
        ]


class AssignmentSerializer(serializers.Serializer):
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.MANAGER]
        )
    )
