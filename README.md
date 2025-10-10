This application is a Betway Casino Bot designed to automate gameplay in the "Aviator" game on the Betway
  platform. Here's what it does:

   1. Automated Login: The bot automatically logs into the Betway website using stored credentials (mobile
      number and password).

   2. Game Navigation: It navigates to the Aviator casino game, which is a multiplier-based betting game where
      players try to cash out before a multiplier crashes.

   3. Automated Betting: The bot places bets automatically using a RandomBetPlacer class that:
      - Waits random intervals between placing bets (2-5 rounds)
      - Places a fixed bet amount of 2 ZAR
      - Interacts with game elements in the iframe

   4. Multiplier Monitoring: Uses OCR (Optical Character Recognition with Tesseract) to read the current
      multiplier from a cropped region of the game screen.

   5. Auto Cash Out: When the multiplier reaches a target value (1.1x in this code), it automatically clicks
      the cash-out button to secure winnings.

   6. Loop Operation: The bot runs continuously, placing bets at random intervals and attempting to cash out at
       the target multiplier.

  Essentially, this is a bot that plays the Aviator game automatically, placing bets and trying to cash out
  when the multiplier reaches a predetermined threshold. The approach seems to be a conservative strategy of
   taking small, frequent wins rather than aiming for larger multipliers that come with higher risk of
  crashing.

  The bot uses Selenium WebDriver with undetected ChromeDriver to interact with the website, OCR for reading
   game values, and threading for concurrent operations.
