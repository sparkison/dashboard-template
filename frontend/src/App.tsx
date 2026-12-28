import { Moon, Sun, Trash2 } from "lucide-react"
import { useTheme } from "next-themes"
import { useState } from "react"

import { Footer } from "@/components/footer"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { UnlockForm } from "@/components/unlock-form"
import { useAuth, useChange, useEntries } from "@/hooks/use-data"
import { api } from "@/lib/api"

export default function App() {
  const { data: auth, error } = useAuth()
  const { resolvedTheme, setTheme } = useTheme()
  const locked = !!auth?.required && !auth.authenticated

  return (
    <div className="flex min-h-svh flex-col">
      <header className="sticky top-0 z-20 border-b bg-background/80 pt-[env(safe-area-inset-top)] backdrop-blur">
        <div className="mx-auto flex h-14 max-w-screen-2xl items-center justify-between px-4">
          <div className="flex items-center gap-2 font-semibold">
            <img src="/favicon.svg" alt="" className="size-7" /> My Dashboard
          </div>
          <Button variant="ghost" size="icon" aria-label="Toggle theme" onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}>
            {resolvedTheme === "dark" ? <Sun /> : <Moon />}
          </Button>
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-screen-2xl flex-1 flex-col gap-4 px-3 py-4 sm:px-4 sm:py-6">
        {error && (
          <p role="alert" className="p-12 text-center text-muted-foreground">
            Couldn’t reach the server: {error.message}
          </p>
        )}
        {auth && !(auth.private && locked) && <Entries locked={locked} />}
        {locked && (
          <Card className="mx-auto w-full max-w-sm">
            <CardHeader>
              <CardTitle>{auth.private ? "This dashboard is locked" : "Unlock to make changes"}</CardTitle>
            </CardHeader>
            <CardContent>
              <UnlockForm />
            </CardContent>
          </Card>
        )}
      </main>
      <Footer />
    </div>
  )
}

/** The example: replace it with your own. */
function Entries({ locked }: { locked: boolean }) {
  const { data = [] } = useEntries()
  const [text, setText] = useState("")
  const add = useChange(api.addEntry, () => setText(""))
  const remove = useChange(api.removeEntry)
  return (
    <Card>
      <CardHeader>
        <CardTitle>Entries</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {!locked && (
          <form
            className="flex gap-2"
            onSubmit={(e) => {
              e.preventDefault()
              if (text.trim()) add.mutate(text)
            }}
          >
            <Input aria-label="New entry" placeholder="New entry" maxLength={200} value={text} onChange={(e) => setText(e.target.value)} />
            <Button type="submit" disabled={!text.trim() || add.isPending}>
              Add
            </Button>
          </form>
        )}
        {!data.length && <p className="text-muted-foreground">Nothing here yet.</p>}
        <ul className="divide-y">
          {data.map((e) => (
            <li key={e.id} className="flex items-center justify-between gap-4 py-2">
              <span className="min-w-0 break-words">{e.text}</span>
              {!locked && (
                <Button variant="ghost" size="icon" aria-label={`Remove ${e.text}`} onClick={() => remove.mutate(e.id)}>
                  <Trash2 />
                </Button>
              )}
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  )
}
