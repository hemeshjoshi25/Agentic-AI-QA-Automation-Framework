Feature: OrangeHRM Authentication
  As an OrangeHRM user
  I want to log in and log out securely
  So that I can access or leave the HR portal

  @smoke @regression @positive @ui @unauthenticated
  Scenario: Valid login and logout
    Given the user is on the OrangeHRM login page
    When the user logs in with valid Admin credentials
    Then the Dashboard heading should be visible
    When the user logs out from the profile menu
    Then the Login button should be visible

  @regression @negative @ui @unauthenticated
  Scenario Outline: Invalid login shows error alert
    Given the user is on the OrangeHRM login page
    When the user logs in with username "<username>" and password "<password>"
    Then an "<message>" error message should be visible

    Examples:
      | username | password      | message             |
      | Admin    | wrongpassword | Invalid credentials |
      | unknown  | admin123      | Invalid credentials |
