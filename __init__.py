import datetime
from flask import Blueprint

from CTFd.models import Challenges, db, Flags, Solves, Awards
from CTFd.plugins import register_plugin_assets_directory
from CTFd.plugins.challenges import CHALLENGE_CLASSES, BaseChallenge
from CTFd.plugins.flags import get_flag_class
from CTFd.plugins.migrations import upgrade
from CTFd.utils.user import get_locale


class GolfHoleChallengeModel(Challenges):
    __mapper_args__ = {"polymorphic_identity": "golfholechallenge"}
    
    def __init__(self, *args, **kwargs):
        super(GolfHoleChallengeModel, self).__init__(**kwargs)


# Note: legacy subquestion tables/mappings removed in favor of a golf hole model.
# We store the hole par in `challenges.value` for simplicity.


class GolfHoleChallengeType(BaseChallenge):
    id = "golfholechallenge"  # Unique identifier used to register challenges
    name = "Golf Hole Challenge"  # Name of a challenge type
    templates = {  # Templates used for each aspect of challenge editing & viewing
        "create": "/plugins/subquestionchallenge/assets/create.html",
        "update": "/plugins/subquestionchallenge/assets/update.html",
        "view": "/plugins/subquestionchallenge/assets/view.html",
    }
    scripts = {  # Scripts that are loaded when a template is loaded
        "create": "/plugins/subquestionchallenge/assets/create.js",
        "update": "/plugins/subquestionchallenge/assets/update.js",
        "view": "/plugins/subquestionchallenge/assets/view.js",
    }
    # Route at which files are accessible. This must be registered using register_plugin_assets_directory()
    route = "/plugins/subquestionchallenge/assets/"
    # Blueprint used to access the static_folder directory.
    blueprint = Blueprint(
        "subquestionchallenge",
        __name__,
        template_folder="templates",
        static_folder="assets",
    )
    challenge_model = GolfHoleChallengeModel

    @classmethod
    def create(cls, request):
        """
        This method is used to process the challenge creation request.
        """
        data = request.form or request.get_json()

        # Collect valid challenge fields
        valid_challenge_fields = {
            'name', 'description', 'connection_info', 'next_id',
            'max_attempts', 'value', 'category', 'type', 'state', 'requirements'
        }

        challenge_data = {}
        for key, value in data.items():
            if key in valid_challenge_fields:
                challenge_data[key] = value

        # Extract par; store par in challenges.value
        par = None
        if 'par' in data and data.get('par') is not None:
            try:
                par = int(data.get('par'))
            except (ValueError, TypeError):
                par = None

        if par is None:
            # Default to 0 if not provided
            par = 0

        challenge_data['value'] = par

        if 'state' not in challenge_data:
            challenge_data['state'] = 'hidden'

        challenge = cls.challenge_model(**challenge_data)
        db.session.add(challenge)
        db.session.commit()

        return challenge

    @classmethod
    def read(cls, challenge):
        """
        This method is used to access the data of a challenge in a format processable by the front end.
        """
        challenge = cls.challenge_model.query.filter_by(id=challenge.id).first()

        data = {
            "id": challenge.id,
            "name": challenge.name,
            "value": challenge.value,
            "par": challenge.value,  # expose par explicitly
            "description": challenge.description,
            "connection_info": challenge.connection_info,
            "next_id": challenge.next_id,
            "category": challenge.category,
            "state": challenge.state,
            "max_attempts": challenge.max_attempts,
            "type": challenge.type,
            "user_locale": {"zh_TW": "zh_Hant_TW"}.get(get_locale(), get_locale()), # Pass user's current locale to the frontend
            "type_data": {
                "id": cls.id,
                "name": cls.name,
                "templates": cls.templates,
                "scripts": cls.scripts,
            },
        }
        return data

    @classmethod
    def update(cls, challenge, request):
        """
        This method is used to update the information associated with a challenge.
        """
        data = request.form or request.get_json()
        
        for attr, value in data.items():
            # Skip fields that shouldn't be updated directly
            if attr in ("submit", "type"):
                continue
            setattr(challenge, attr, value)
        
        db.session.commit()
        return challenge

    @classmethod
    def attempt(cls, challenge, request):
        """
        This method is used to check whether a given input is right or wrong.
        """
        data = request.form or request.get_json()
        # Expect strokes integer
        strokes = data.get('strokes')

        # Debug
        print(f"DEBUG: Received attempt data: {data}")

        try:
            strokes = int(strokes)
        except (ValueError, TypeError):
            return False, "Invalid strokes value"

        # Authoritative par comes from challenge.value
        par = challenge.value if challenge.value is not None else 0
        score = strokes - int(par)

        # Record an Award for this user/team representing the signed score
        from CTFd.utils.user import get_current_user, get_current_team, get_ip
        user = get_current_user()
        team = get_current_team()

        # Create an award record so the scoreboard picks up the numeric value
        award = Awards(
            name=f"Golf: {challenge.name}",
            description=f"Strokes: {strokes}, Par: {par}",
            value=score,
            user_id=user.id if user else None,
            team_id=team.id if team else None,
        )
        db.session.add(award)
        db.session.commit()

        # Return success with details for the frontend
        return True, {"strokes": strokes, "par": par, "score": score, "message": "Recorded"}

    @classmethod
    def solve(cls, user, team, challenge, request):
        """
        This method is used to insert Solves into the database.
        Only create solve record for golf holes by delegating to the base implementation.
        """
        # For golf holes, normal solve semantics apply (use base implementation)
        super().solve(user, team, challenge, request)

    @classmethod
    def delete(cls, challenge):
        """
        This method is used to delete the information associated with a challenge.
        """
        # Remove the challenge and any solves referencing it
        Challenges.query.filter_by(id=challenge.id).delete()
        Solves.query.filter_by(challenge_id=challenge.id).delete()
        db.session.commit()

    @classmethod
    def fail(cls, user, team, challenge, request):
        """
        This method is used to insert wrong submissions into the database.
        """
        pass


def load(app):
    print("<<<<< GolfHoleChallenge: Attempting to run upgrade() >>>>>", flush=True)
    upgrade(plugin_name="subquestionchallenge")
    print("<<<<< GolfHoleChallenge: Finished running upgrade() >>>>>", flush=True)
    app.register_blueprint(GolfHoleChallengeType.blueprint)
    CHALLENGE_CLASSES["golfholechallenge"] = GolfHoleChallengeType
    register_plugin_assets_directory(
        app, base_path="/plugins/subquestionchallenge/assets/"
    )
    print("<<<<< GolfHoleChallenge: Plugin loaded successfully >>>>>", flush=True) 