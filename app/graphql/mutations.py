CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
"""


UPDATE_CARD_FIELD_MUTATION = """
mutation updateCardField($input: UpdateCardFieldInput!) {
  updateCardField(input: $input) {
    card {
      id
      title
    }
  }
}
"""

# https://developers.pipefy.com/reference/cards#card-mutations