- **Verify workflow: pull requests from main's build.** The workflow and helper
  that the verify workflow audit job entry says to take also start a pull
  request from main's build; its compile job asks for `actions: read` to find
  main's run (#899).
