Shadow DOM approach

1. Problem
There are some websites which create new class names each time the page is reloaded. If our automation relies upon these then our locators won’t work and our tests will fail.

 2. Strategy
I would start at the main DOM and work my way into each open shadow-root until I found what I was looking for. I would rather use attributes such as `role`, `aria-label` or `data-qa-state`.

3. Closed Shadow-roots
A closed shadow-root can’t be accessed via normal JS DOM methods. In this instance I would use the browsers accessibility-tree and find the element by its role, name, state.

4. Limitation
If the element inside the closed-shadow-root had no accessible name, role or other info then this approach would not work.