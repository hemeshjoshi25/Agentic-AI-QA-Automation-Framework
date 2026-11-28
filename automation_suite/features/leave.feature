Feature: OrangeHRM Leave Management
  As an authenticated Admin
  I want to view the Leave List controls
  So that I can filter and manage employee leave requests

  @regression @positive @ui
  Scenario: Leave List controls are visible
    Given the user is logged into OrangeHRM as Admin
    When the user navigates to the "Leave" module
    Then the Leave Search and Reset buttons should be visible
