import inspect
from typing import Any, Type, Optional

from fastapi import Form, Depends
from pydantic import BaseModel

def pascalize(s: str) -> str:
    words = s.split("_")
    return "".join(word.capitalize() for word in words)


def as_form(cls: Type[BaseModel]) -> Type[BaseModel]:
    """
    Adds an `as_form` class method to decorated models. The `as_form` class
    method can be used with `FastAPI` endpoints.

    Args:
        cls: The model class to decorate.

    Returns:
        The decorated class.

    """

    def make_form_parameter(field, name: Optional[str] = None) -> Any:
        """
        Converts a field from a `Pydantic` model to the appropriate `FastAPI`
        parameter type.

        Args:
            field: The field to convert.

        Returns:
            Either the result of `Form`, if the field is not a sub-model, or
            the result of `Depends` if it is.

        """
        # Support both pydantic v1 ModelField and pydantic v2 FieldInfo
        # Determine field type, default and required flag in a version-agnostic way.
        if hasattr(field, "type_"):
            # pydantic v1 ModelField
            field_type = getattr(field, "type_", None)
            default = getattr(field, "default", ...)
            required = getattr(field, "required", False)
            field_name = getattr(field, "name", name)
        else:
            # pydantic v2 FieldInfo from `model_fields`
            field_type = getattr(field, "annotation", None)
            default = getattr(field, "default", ...)
            # In v2 the FieldInfo doesn't always expose `required`; infer from default
            required = getattr(field, "required", False) or default is ...
            field_name = name

        # If this is a sub-model, use Depends on its `as_form` method.
        try:
            is_submodel = isinstance(field_type, type) and issubclass(field_type, BaseModel)
        except Exception:
            is_submodel = False

        if is_submodel:
            assert hasattr(field_type, "as_form"), (
                f"Sub-model class for {field_name} field must be decorated with `as_form` too."
            )
            return Depends(field_type.as_form)

        # Otherwise return a Form parameter using the field's default/required status.
        return Form(default) if not required else Form(...)

    new_params = []
    # Handle both pydantic v1 (`__fields__` with ModelField objects) and
    # pydantic v2 (`model_fields` with FieldInfo objects).
    # Check for model_fields first (pydantic v2) since v2 may still have __fields__.
    if hasattr(cls, "model_fields"):
        for name, field in cls.model_fields.items():
            alias = getattr(field, "alias", name)
            if alias is None:
                alias = name
            new_params.append(
                inspect.Parameter(
                    alias,
                    inspect.Parameter.POSITIONAL_ONLY,
                    default=make_form_parameter(field, name=name),
                )
            )
    elif hasattr(cls, "__fields__"):
        for field in cls.__fields__.values():
            alias = getattr(field, "alias", getattr(field, "name", None))
            if alias is None:
                alias = getattr(field, "name", None)
            new_params.append(
                inspect.Parameter(
                    alias,
                    inspect.Parameter.POSITIONAL_ONLY,
                    default=make_form_parameter(field),
                )
            )

    async def _as_form(**data):
        return cls(**data)

    sig = inspect.signature(_as_form)
    sig = sig.replace(parameters=new_params)
    _as_form.__signature__ = sig
    setattr(cls, "as_form", _as_form)
    return cls

#
# def form_body(cls):
#     cls.__signature__ = cls.__signature__.replace(
#         parameters=[
#             arg.replace(default=Form(...))
#             for arg in cls.__signature__.parameters.values()
#         ]
#     )
#     return cls
#
#
# def form_body_model(cls: Type[BaseModel]):
#     """Adds an as_form class method to decorated models.
#
#     The as_form class method can be used with FastAPI endpoints to treat the
#     model as a form body, eliminating the need to have all of the form fields
#     described in the endpoint function definition.
#
#     Example usage:
#     @form_body_model
#     class MessageIn(BaseModel):
#         from_number: str = Form(
#             ...,
#             alias='FromNumber',
#             example='+18445551212',
#             description='Sender Phone Number',
#         )
#         to_number: str = Form(
#             ...,
#             alias='ToNumber',
#             example='+18885551212',
#             description='Recipient Phone Number',
#         )
#         body: str = Form(
#             ...,
#             alias='Body',
#             example='Happy Birthday',
#             description='Text message body',
#         )
#         delivery_time: Optional[datetime.datetime] = Form(
#             '',
#             alias='ApiVersion',
#             example='2021-03-10T07:00:00-0500',
#             description='Scheduled time for delivery (default is immediate)',
#         )
#         log_comment: Optional[str] = Form(
#             '',
#             alias='Body',
#             example='This is a test',
#             description='Comments that are captured in the log',
#         )
#
#
#     @route.post('/message/schedule')
#     async def schedule_message(data: MessageIn = Depends(MessageIn.as_form)):
#         # data is a Pydantic model with parsed form post data
#         print(data.dict())
#         return data.dict()
#     """
#     new_params = []
#     for field in cls.__fields__.values():
#         new_params.append(
#             inspect.Parameter(
#                 field.alias,
#                 inspect.Parameter.POSITIONAL_ONLY,
#                 annotation=cls.__annotations__[field.name],
#                 default=(
#                     Form(
#                         field.default if not field.required else ...,
#                         description=field.field_info.description,
#                         alias=field.alias,
#                         ge=getattr(field, 'ge', None),
#                         gt=getattr(field, 'gt', None),
#                         le=getattr(field, 'le', None),
#                         lt=getattr(field, 'lt', None),
#                         max_length=getattr(field, 'max_length', None),
#                         min_length=getattr(field, 'min_length', None),
#                         regex=getattr(field, 'regex', None),
#                         title=getattr(field, 'title', None),
#                         media_type=getattr(field, 'media_type', None),
#                         **field.field_info.extra,
#                     )
#                 ),
#             )
#         )
#
#     async def _as_form(**data):
#         return cls(**data)
#
#     sig = inspect.signature(_as_form)
#     sig = sig.replace(parameters=new_params)
#     _as_form.__signature__ = sig
#     setattr(cls, 'as_form', _as_form)
#
#     return cls
#
