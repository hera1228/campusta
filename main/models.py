# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150)

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255)
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.IntegerField()
    username = models.CharField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    is_staff = models.IntegerField()
    is_active = models.IntegerField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'


class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user', 'group'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user', 'permission'),)


class ChatJoined(models.Model):
    chat_joined_id = models.AutoField(primary_key=True)
    user = models.ForeignKey('Usert', models.DO_NOTHING)
    chatroom = models.ForeignKey('Chatroom', models.DO_NOTHING)
    chat_joined_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'chat_joined'


class Chatroom(models.Model):
    chatroom_id = models.AutoField(primary_key=True)
    chatroom_status = models.IntegerField()
    chatroom_created_at = models.DateTimeField()
    chatroom_name = models.CharField(max_length=255)
    match = models.ForeignKey('Matching', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'chatroom'


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField(max_length=200)
    action_flag = models.PositiveSmallIntegerField()
    change_message = models.TextField()
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100)
    model = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class Location(models.Model):
    loc_id = models.AutoField(primary_key=True)
    loc = models.CharField(max_length=10)
    loc_category = models.ForeignKey('LocationCategory', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'location'


class LocationCategory(models.Model):
    loc_category_id = models.AutoField(primary_key=True)
    loc_category = models.CharField(max_length=5)

    class Meta:
        managed = False
        db_table = 'location_category'


class LocationMatch(models.Model):
    loc_match_id = models.AutoField(primary_key=True)
    match = models.ForeignKey('Matching', models.DO_NOTHING)
    loc = models.ForeignKey(Location, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'location_match'
        unique_together = (('match', 'loc'),)


class MatchMember(models.Model):
    match_join_id = models.AutoField(primary_key=True)
    match = models.ForeignKey('Matching', models.DO_NOTHING)
    user = models.ForeignKey('Usert', models.DO_NOTHING)
    match_joined_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'match_member'


class Matching(models.Model):
    match_id = models.AutoField(primary_key=True)
    headcount = models.IntegerField()
    timetable = models.ForeignKey('Timetable', models.DO_NOTHING)
    match_status = models.IntegerField()
    match_created_at = models.DateTimeField()
    user = models.ForeignKey('Usert', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'matching'


class Message(models.Model):
    message_id = models.AutoField(primary_key=True)
    chatroom = models.ForeignKey(Chatroom, models.DO_NOTHING)
    user = models.ForeignKey('Usert', models.DO_NOTHING)
    content = models.TextField()
    sent_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'message'


class Timetable(models.Model):
    timetable_id = models.AutoField(primary_key=True)
    transit_time = models.TimeField()
    dep_arr_flag = models.IntegerField()
    day = models.IntegerField()
    transit_type = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'timetable'

class UserStatus(models.Model):
    status_id = models.AutoField(primary_key=True)
    statust = models.CharField(unique=True, max_length=10)

    class Meta:
        managed = False
        db_table = 'user_status'


class Usert(models.Model):
    user_id = models.AutoField(primary_key=True)
    user_name = models.CharField(max_length=255)
    student_num = models.CharField(max_length=9)
    status = models.ForeignKey(UserStatus, models.DO_NOTHING)
    email = models.CharField(max_length=255)
    email_verified = models.IntegerField()
    phone_num = models.CharField(max_length=11)
    phone_verified = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'usert'

