import { completionDefinitions } from './pages/algorithms/completionDefinitions.js'
import { securityDefinitions } from './pages/algorithms/securityLabDefinitions.js'
import ChapterLab from './pages/algorithms/ChapterLab.jsx'
import { Routes, Route } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout.jsx'
import Dashboard from './pages/Dashboard.jsx'
import ComingSoon from './pages/ComingSoon.jsx'
import CaesarCipher from './pages/algorithms/CaesarCipher.jsx'
import MatrixCipher from './pages/algorithms/MatrixCipher.jsx'
import SequenceCipher from './pages/algorithms/SequenceCipher.jsx'
import MonoalphabeticCipher from './pages/algorithms/MonoalphabeticCipher.jsx' // <-- Add this import
import PlayfairCipher from './pages/algorithms/PlayfairCipher.jsx'
import HillCipher from './pages/algorithms/HillCipher.jsx'
import TranspositionCipher from './pages/algorithms/TranspositionCipher.jsx'
import RC4Cipher from './pages/algorithms/RC4Cipher.jsx'
import RSACipher from './pages/algorithms/RSACipher.jsx'
import AESCipher from './pages/algorithms/AESCipher.jsx'

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        
        {/* Specific Algorithm Routes */}
        <Route path="algorithms/caesar" element={<CaesarCipher />} />
        <Route path="algorithms/playfair" element={<MatrixCipher key="playfair" cipher="playfair" />} />
        <Route path="algorithms/hill" element={<MatrixCipher key="hill" cipher="hill" />} />
        <Route path="algorithms/transposition" element={<SequenceCipher key="transposition" cipher="transposition" />} />
        <Route path="algorithms/rc4" element={<SequenceCipher key="rc4" cipher="rc4" />} />
        <Route path="algorithms/monoalphabetic" element={<MonoalphabeticCipher />} /> {/* <-- Add this route */}
        <Route path="algorithms/playfair" element={<PlayfairCipher />} />
        <Route path="algorithms/hill" element={<HillCipher />} />
        <Route path="algorithms/transposition" element={<TranspositionCipher />} />
        <Route path="algorithms/rc4" element={<RC4Cipher />} />
        <Route path="algorithms/rsa" element={<RSACipher />} />
        <Route path="algorithms/aes" element={<AESCipher />} />
        
        <Route path="algorithms/diffie-hellman" element={<ChapterLab key="diffie-hellman" slug="diffie-hellman" />} />
        <Route path="algorithms/elgamal" element={<ChapterLab key="elgamal" slug="elgamal" />} />
        <Route path="algorithms/ecc" element={<ChapterLab key="ecc" slug="ecc" />} />
        <Route path="algorithms/sha512" element={<ChapterLab key="sha512" slug="sha512" />} />
        <Route path="algorithms/sha3" element={<ChapterLab key="sha3" slug="sha3" />} />
        <Route path="algorithms/mac" element={<ChapterLab key="mac" slug="mac" />} />
        <Route path="algorithms/hmac" element={<ChapterLab key="hmac" slug="hmac" />} />
        <Route path="algorithms/rsa-signature" element={<ChapterLab key="rsa-signature" slug="rsa-signature" />} />
        <Route path="algorithms/ecdsa" element={<ChapterLab key="ecdsa" slug="ecdsa" />} />

        {securityDefinitions.map(({ slug }) => <Route key={slug} path={'algorithms/' + slug} element={<ChapterLab key={slug} slug={slug} />} />)}

        {completionDefinitions.map(({ slug }) => <Route key={slug} path={'algorithms/' + slug} element={<ChapterLab key={slug} slug={slug} />} />)}

        {/* Generic fallback for algorithms not yet implemented */}
        <Route path="algorithms/:slug" element={<ComingSoon title="Algorithm page" note="The two-panel algorithm page arrives in Phase 3." />} />
        
        <Route path="theory-notes" element={<ComingSoon title="Theory notes" />} />
        <Route path="practice" element={<ComingSoon title="Practice sets" />} />
        <Route path="references" element={<ComingSoon title="References" />} />
        <Route path="about" element={<ComingSoon title="About CryptoLab" />} />
        <Route path="*" element={<ComingSoon title="Page not found" note="Check the address or go back to the dashboard." />} />
      </Route>
    </Routes>
  )
}
