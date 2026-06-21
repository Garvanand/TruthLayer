// Reusing GlassRoom Day 09 pattern
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "truthlayer-verify",
    title: "Verify with TruthLayer",
    contexts: ["selection"]
  });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "truthlayer-verify") {
    const selectedText = info.selectionText;
    
    // Check for near-duplicates first
    fetch(`http://localhost:8027/api/v1/truth/check_duplicate?text=${encodeURIComponent(selectedText)}`)
      .then(response => response.json())
      .then(data => {
        if (data.duplicate_found) {
          // Open the existing evidence chain
          chrome.tabs.create({ url: data.chain_url });
        } else {
          // Submit new claim
          fetch("http://localhost:8027/api/v1/truth/verify", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              original_text: selectedText,
              submitted_by: "extension_user"
            })
          })
          .then(res => res.json())
          .then(resData => {
            // Open the new pending verification page
            chrome.tabs.create({ url: `https://truthlayer.agentos.dev/claims/${resData.claim_id}` });
          });
        }
      })
      .catch(err => console.error("TruthLayer API Error", err));
  }
});
