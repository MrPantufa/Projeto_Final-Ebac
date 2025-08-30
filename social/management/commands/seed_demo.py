from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from social.models import Profile, Post, Comment
from random import choice, randint

LOREM = [
    "Primeiro post!",
    "Olá, mundo do Twiclone.",
    "Django > *",
    "Escrevendo código e tomando café.",
    "Mais um dia, mais um commit.",
    "Python é vida.",
]

class Command(BaseCommand):
    help = "Cria usuários, follows, posts e comentários de exemplo."

    def handle(self, *args, **kwargs):
        usernames = ["alice", "bob", "carol"]
        users = []
        for uname in usernames:
            user, created = User.objects.get_or_create(username=uname, defaults={"email": f"{uname}@mail.com"})
            if created:
                user.set_password("12345678")
                user.save()
            users.append(user)

        # follows
        for u in users:
            for v in users:
                if u != v:
                    u.profile.follows.add(v.profile)

        # posts e comments
        for u in users:
            for _ in range(3):
                p = Post.objects.create(user=u, content=choice(LOREM))
                # likes aleatórios
                for liker in users:
                    if randint(0, 1):
                        p.likes.add(liker)
                # comments aleatórios
                for _ in range(randint(0, 2)):
                    Comment.objects.create(user=choice(users), post=p, content=choice(LOREM))

        self.stdout.write(self.style.SUCCESS("Seed concluído. Users: alice/bob/carol (senha: 12345678)"))
