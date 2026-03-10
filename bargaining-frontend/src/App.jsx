import { useState, useEffect } from "react"

export default function App() {
  const [offer, setOffer] = useState("")
  const [response, setResponse] = useState(null)
  const [sessionId, setSessionId] = useState(null)   // ✅ add this
  const [highestPrice, setHighestPrice] = useState(null) // ✅ add this

   useEffect(() => {
    startNegotiation()
  }, [])

  const startNegotiation = async () => {
    const res = await fetch("http://127.0.0.1:8000/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        hp: 849,
        mp: 700,
        lp: 600
      })
    })

    const data = await res.json()
    setSessionId(data.session_id)
    setHighestPrice(data.hp)

  }
  const sendOffer = async () => {
    if (!sessionId) return
    if (!offer) return   // 👈 ADD THIS

    const res = await fetch("http://127.0.0.1:8000/offer", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        session_id: sessionId,
        buyer_offer: Number(offer),
      }),
    })

    const data = await res.json()
    setResponse(data)
    // if (data.price) {
    // setHighestPrice(data.price)
    // }
  }

  return (
    <div className="min-h-screen bg-gray-950 text-white flex items-center justify-center">
      <div className="bg-gray-900 p-8 rounded-2xl shadow-xl w-96 space-y-6">
        <h1 className="text-2xl font-bold text-center">
          Amazon Bargaining Simulator
        </h1>

        <div className="text-center">
          <p className="text-gray-400">Displayed Price</p>
          <p className="text-3xl font-bold">
          {highestPrice !== null ? `$${highestPrice}` : "Loading..."}          </p>
        </div>

        <input
          type="number"
          placeholder="Enter your offer"
          className="w-full p-3 rounded-lg bg-gray-800 border border-gray-700 focus:outline-none"
          value={offer}
          onChange={(e) => setOffer(e.target.value)}
        />

        <button
          onClick={sendOffer}
          className="w-full bg-blue-600 hover:bg-blue-700 transition p-3 rounded-lg font-semibold"
        >
          Make Offer
        </button>

        {response && (
          <div className="bg-gray-800 p-4 rounded-lg text-center">
            <p>Status: {response.status}</p>
            {response.price && <p>Counter Price: ${response.price}</p>}
          </div>
        )}
      </div>
    </div>
  )
}