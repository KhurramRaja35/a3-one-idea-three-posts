from pydantic import BaseModel, Field, field_validator

X_LIMIT = 280  # an X post must have FEWER characters than this


class Posts(BaseModel):
    linkedin: str = Field(
        description="Professional LinkedIn post, 2 to 4 short paragraphs separated by a blank line")
    x: str = Field(description="X post, fewer than 280 characters")
    instagram: str = Field(description="Instagram caption that ends with hashtags")

    @field_validator("x")
    @classmethod
    def x_under_limit(cls, value):
        if len(value) >= X_LIMIT:
            raise ValueError(
                f"X draft is {len(value)} characters; it must be under {X_LIMIT}")
        return value

    @field_validator("linkedin")
    @classmethod
    def linkedin_has_paragraphs(cls, value):
        paragraphs = [p for p in value.split("\n\n") if p.strip()]
        if len(paragraphs) < 2:
            raise ValueError(
                "LinkedIn draft must have at least 2 short paragraphs separated by a blank line")
        return value

    @field_validator("instagram")
    @classmethod
    def instagram_has_hashtags(cls, value):
        if value.count("#") < 3:
            raise ValueError("Instagram caption must include at least 3 hashtags")
        return value