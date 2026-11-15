package dev.gbppimentel.hades;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.JSONObject;
/** Fixed-purpose, read-only Cocoon metadata reader run by the firmware bridge. */
public final class PlaytimeReader {
 public static void main(String[] args){SQLiteDatabase db=null;try{
  db=SQLiteDatabase.openDatabase("/data/user/0/rip.moth.cocoonshell/databases/cocoon_db",null,SQLiteDatabase.OPEN_READONLY|SQLiteDatabase.NO_LOCALIZED_COLLATORS);
  long minutes=0,gameId=-1;
  try(Cursor c=db.rawQuery("SELECT id,playTimeMinutes FROM games WHERE displayName='Hades' COLLATE NOCASE LIMIT 2",null)){if(c.moveToFirst()){gameId=c.getLong(0);minutes=Math.max(0,c.getLong(1));if(c.moveToNext())gameId=-1;}}
  if(gameId<0){System.out.println("{}");return;}
  try(Cursor c=db.rawQuery("SELECT startTimeMs,pauseStartedAtMs,excludedDurationMs FROM pending_game_sessions WHERE gameId=? AND finalizedAtMs IS NULL AND state IN ('ACTIVE','PAUSED','GRACE') ORDER BY createdAtMs DESC LIMIT 1",new String[]{Long.toString(gameId)})){
   if(c.moveToFirst()){long now=System.currentTimeMillis(),end=c.isNull(1)?now:Math.min(now,c.getLong(1));minutes+=Math.max(0,end-c.getLong(0)-c.getLong(2))/60000;}
  }
  System.out.println(new JSONObject().put("minutes",minutes).put("source","Cocoon").put("scope","Thor").toString());
 }catch(Exception e){System.out.println("{}");}finally{if(db!=null)db.close();}}
}
