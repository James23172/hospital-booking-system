package com.hanson.hospital.service;
import com.hanson.hospital.service.impl.HospitalServiceImpl;
import com.hanson.hospital.mapper.ScheduleMapper;
import com.hanson.hospital.mapper.OrderInfoMapper;
import com.hanson.hospital.model.Schedule;
import com.hanson.hospital.model.OrderInfo;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;
class BookingRegressionTest {
 HospitalServiceImpl service; ScheduleMapper schedules; OrderInfoMapper orders; Schedule schedule;
 @BeforeEach void setUp(){
  service=new HospitalServiceImpl();schedules=mock(ScheduleMapper.class);orders=mock(OrderInfoMapper.class);
  ReflectionTestUtils.setField(service,"hospitalMapper",schedules);ReflectionTestUtils.setField(service,"orderInfoMapper",orders);
  schedule=new Schedule();schedule.setId(7L);schedule.setHoscode("demo");schedule.setDepcode("dept");schedule.setAmount("10.00");schedule.setStatus(1);schedule.setAvailableNumber(1);schedule.setReservedNumber(3);
  when(schedules.selectById(anyString())).thenReturn(schedule);when(schedules.selectById(anyLong())).thenReturn(schedule);
  when(schedules.selectOne(any())).thenAnswer(i -> {schedule.setAvailableNumber(Math.max(0,schedule.getAvailableNumber()-1));return schedule;});
  when(schedules.update(any(),any())).thenReturn(1);when(orders.update(any(),any())).thenReturn(1);
 }
 Map<String,Object> params(){Map<String,Object> p=new HashMap<>();p.put("hoscode","demo");p.put("depcode","dept");p.put("hosScheduleId","7");p.put("reserveDate","2099-01-01");p.put("reserveTime","0");p.put("amount","10.00");return p;}
 @Test void cancelledSlotsDoNotReuseBookingNumbers(){when(orders.maxBookingNumber(7L)).thenReturn(2);assertEquals(3,service.submitOrder(params()).get("number"));}
 @Test void lastSlotCanBeBooked(){assertEquals(0,service.submitOrder(params()).get("availableNumber"));}
 @Test void usesRequestedHospitalSchedule(){schedule.setAvailableNumber(2);service.submitOrder(params());verify(schedules).selectById("7");}
 @Test void cancelledOrderDoesNotRestoreAgain(){OrderInfo o=new OrderInfo();o.setId(9L);o.setScheduleId(7L);o.setOrderStatus(-1);when(orders.selectById("9")).thenReturn(o);Map<String,Object> p=new HashMap<>();p.put("hoscode","demo");p.put("hosRecordId","9");service.updateCancelStatus(p);verify(orders,never()).updateById(any());verify(schedules,never()).update(any(),any());}
 @Test void cancellationRestoresInventory(){OrderInfo o=new OrderInfo();o.setId(9L);o.setScheduleId(7L);o.setOrderStatus(0);when(orders.selectById("9")).thenReturn(o);Map<String,Object> p=new HashMap<>();p.put("hoscode","demo");p.put("hosRecordId","9");service.updateCancelStatus(p);verify(schedules).update(any(),any());}
}
