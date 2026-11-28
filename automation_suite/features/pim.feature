Feature: OrangeHRM PIM Employee Management
  As an authenticated Admin
  I want to search employees and open the Add Employee form
  So that I can manage employee records

  @regression @positive @ui
  Scenario Outline: Search employees and open Add Employee form
    Given the user is logged into OrangeHRM as Admin
    When the user navigates to the "PIM" module
    And searches employees by hint "<hint>"
    And opens the Add Employee form
    Then the Add Employee First Name and Last Name fields should be visible

    Examples:
      | hint |
      | a    |
