
"""Add courses and enrolments tables

Revision ID: e528d0fbac18
Revises:
Create Date: 2026-12-23 20:36:06.667227
"""

from alembic import op
import sqlalchemy as sa


revision = 'e528d0fbac18'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'courses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('course_name', sa.String(length=150), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('course_name')
    )

    op.create_table(
        'enrolments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column(
            'student_id',
            sa.BigInteger().with_variant(sa.Integer(), 'sqlite'),
            nullable=False
        ),
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.text('CURRENT_TIMESTAMP'),
            nullable=True
        ),
        sa.ForeignKeyConstraint(['course_id'], ['courses.id']),
        sa.ForeignKeyConstraint(['student_id'], ['students.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint(
            'student_id',
            'course_id',
            name='unique_student_course'
        )
    )


def downgrade():
    op.drop_table('enrolments')
    op.drop_table('courses')
