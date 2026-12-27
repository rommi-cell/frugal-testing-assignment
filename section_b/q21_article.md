Using Playwright Fault Injection to Test Browser-Side Timing and Recovery
1. Waiting for a Canvas Pixel Instead of Using a Fixed Sleep
When testing browser behaviour, one option is to add a fixed sleep and hope the page has updated before the test continues. This is simple, but it is not very reliable. The application may respond quickly in one run and take longer in another. If the sleep is too short, the test can fail even when the application is working. If it is too long, time is wasted.

In this work, I used a visual condition instead of relying only on a fixed delay. The test watched for a canvas pixel to change from grey to green. This meant the test continued when there was evidence that the expected visual state had appeared, rather than after an assumed amount of time.

Pixel detection also has limits. The colour and location need to be stable, and small rendering differences should be considered. For this page, though, checking the pixel gave a more meaningful signal than choosing an arbitrary sleep duration.
2. Intercepting WebSocket Messages and Releasing Them on a Fibonacci Schedule
The next part was to control message timing rather than allow every message to pass through immediately. I used browser-side WebSocket interception so the test could observe messages and delay their release. The messages were then released according to a Fibonacci-based delay schedule.

Using Fibonacci delays created a defined pattern in which the gaps increased according to the sequence, rather than staying the same for every message. The test compared the observed release gaps with the expected delays. In the recorded run, they matched within the 150 ms tolerance used by the test.

This checked more than whether messages arrived. It checked whether the interception applied the intended timing behaviour. However, the result only demonstrates that the interception and scheduled release worked in that test run. It does not prove that every network condition or browser environment will behave in exactly the same way.
3. Understanding the 172 ms Real-Input Result and the 62.8 ms Browser-Timed Result
Two timing results from the work were different: the real-input run measured about 172 ms, while the browser-timed chain measured 62.8 ms from the state change to the first action. These results are not necessarily contradictory because the measurements covered different paths.

The real-input measurement included overhead from delivering actual input through the test environment. This can involve event delivery, operating-system scheduling, and browser processing. The browser-timed measurement used synthetic events and measured a more limited part of the process from inside the browser.

The 62.8 ms result shows that the browser-timed chain completed quickly in that controlled setup. The 172 ms result includes more of the real-input path. Neither number should be treated as a universal performance figure; both describe specific test runs. The difference shows why it is important to explain how a timing measurement was taken.
4. The Two-Second Localhost Delay on Windows and the Address Change
During testing on Windows, requests using localhost showed an unexpected delay of around two seconds. This made the test appear slower than expected. The delay was not part of the intended Fibonacci schedule; it was related to how the local address was being resolved or handled in that environment.

Changing the address from localhost to 127.0.0.1 removed the delay in the test setup. Using the explicit IPv4 loopback address avoided the extra resolution behaviour affecting the local connection. This mattered because delays outside the feature being tested can distort measurements and lead to incorrect conclusions.

The experience was a reminder to check the test environment before assuming a timing problem belongs to the application. Local networking, name resolution, browser configuration, and operating-system behaviour can all affect automated tests.
5. What the Tests Do Not Prove
The results are useful, but they have limits. The canvas used for pixel detection does not have mouse handlers. The test can detect the visual change from grey to green, but it does not prove that clicking the canvas would trigger the same behaviour in a real user workflow. Detecting a visual state and testing user interaction are two different things.

There is also a gap in the circuit-breaker coverage. The breaker-wrapped chain was exercised, but the circuit breaker's failure path was not tested in the live chain. Because of that, the results do not prove how it handles repeated timeouts or an unavailable dependency. A successful run through the chain does not demonstrate that the breaker opens, rejects calls, and later recovers as expected.

A useful follow-up would deliberately trigger a failure, verify that the breaker changes state, check what happens to later requests, and confirm whether it recovers when the dependency becomes available again. Canvas interaction should also be tested separately if mouse interaction is part of the intended behaviour.
Conclusion
This work showed how Playwright can test more than whether a page loads or a button appears. Waiting for a pixel change, intercepting WebSocket messages, and controlling their release schedule allowed specific browser behaviours to be tested under controlled timing conditions. The timing results also showed why real input and browser-timed synthetic events should be measured separately.

The Windows localhost delay highlighted the effect of the test environment, while the canvas and circuit-breaker gaps showed where more coverage is needed. A useful test report should explain both what was verified and what remains unverified. The passing checks provide evidence for the behaviours exercised in these runs, but they should not be used to claim that untested interactions or failure paths are working.