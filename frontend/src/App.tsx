
import { useState } from 'react'

import MainLayout from './layouts/MainLayout'
import Workspace from './pages/Workspace'
import History from './pages/History'

function App() {

  const [page, setPage] = useState<
    'workspace' | 'history'
  >('workspace')

  return (

    <MainLayout
      page={page}
      onNavigate={setPage}
    >

      <div hidden={page !== 'workspace'}>
        <Workspace />
      </div>

      {page === 'history' && <History />}

    </MainLayout>

  )
}

export default App
