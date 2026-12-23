package com.hanson.yygh.common.helper;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class JwtRegressionTest {
 @Test void supportsSnowflakeUserIds() {
  long id=9007199254740993L;
  assertEquals(id,JwtHelper.getUserId(JwtHelper.createToken(id,"demo")).longValue());
 }
 @Test void malformedTokenIsUnauthenticated() { assertNull(JwtHelper.getUserId("invalid.token")); }
}
