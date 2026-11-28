Feature: OrangeHRM Admin User Management
  As an authenticated Admin
  I want to search system users and open the Add User form
  So that I can manage user accounts

  @regression @positive @ui
  Scenario Outline: Search system users and open Add User form
    Given the user is logged into OrangeHRM as Admin
    When the user navigates to the "Admin" module
    And searches for system user "<username>"
    Then "<username>" should appear in the user results
    When the user opens the Add User form
    Then the "Add User" heading should be visible

    Examples:
      | username |
      | Admin    |
