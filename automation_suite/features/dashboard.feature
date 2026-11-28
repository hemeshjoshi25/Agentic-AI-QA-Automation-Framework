Feature: OrangeHRM Dashboard Navigation
  As an authenticated Admin
  I want to see dashboard widgets and sidebar modules
  So that I can navigate across HR workflows

  @smoke @regression @positive @ui
  Scenario: Dashboard widgets and sidebar modules are visible
    Given the user is logged into OrangeHRM as Admin
    Then the Dashboard heading should be visible
    And at least one dashboard widget should be visible
    And all primary sidebar modules should be visible
